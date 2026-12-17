#!/usr/bin/env bash
# Offline Ossie round trip of both semantic layers, with the converters setup.sh
# installs. Nothing here connects to a warehouse, Databricks or Power BI.
#
# Inputs: in/*.semantic_manifest.json and in/*.osi_document.json, copied from
# dbt/target/ and dbt_bi/target/ after `dbt parse` at commit fff4348.
#
# Not set -e on purpose: a converter that refuses an input is a result, and every
# exit code goes to out/exit-codes.txt.
cd "$(dirname "$0")" || exit 1
here=$(pwd)
rm -rf out
mkdir -p out/dbt out/dbt_bi out/main/dbt out/main/dbt_bi
: > out/exit-codes.txt
rc() { echo "$1 exit=$2" >> out/exit-codes.txt; }

C=.converters/pin
DBT=$C/dbt/.venv/bin/ossie-dbt
DBX=$C/databricks/.venv/bin/ossie-databricks
MS=$C/microsoft/.venv/bin/ossie-microsoft
PY=$C/dbt/.venv/bin/python
VALIDATE=$C/ossie/validation/validate.py
GRADE=$C/ossie/compliance/portability/grader/grade.py
DBT_MAIN=.converters/main/dbt/.venv/bin/ossie-dbt

for p in dbt dbt_bi; do
  o=out/$p

  # MetricFlow semantic_manifest.json to Ossie, with the apache dbt converter
  $DBT msi-to-ossie -i in/$p.semantic_manifest.json -o $o/ossie.yaml --model-name acme_$p 2> $o/msi-to-ossie.log; rc "$p msi-to-ossie" $?
  $PY $VALIDATE $o/ossie.yaml > $o/validate.txt 2>&1; rc "$p validate" $?

  # Ossie to dbt and back, graded
  $DBT ossie-to-msi -i $o/ossie.yaml -o $o/back.semantic_manifest.json 2> $o/ossie-to-msi.log; rc "$p ossie-to-msi" $?
  $DBT msi-to-ossie -i $o/back.semantic_manifest.json -o $o/back.ossie.yaml --model-name acme_$p 2> $o/back.msi-to-ossie.log; rc "$p back msi-to-ossie" $?
  cat $o/ossie-to-msi.log $o/back.msi-to-ossie.log > $o/roundtrip.diagnostics.txt
  $PY $GRADE --input $o/ossie.yaml --returned $o/back.ossie.yaml --converter dbt --diagnostics $o/roundtrip.diagnostics.txt > $o/grade.dbt.txt 2>&1; rc "$p grade dbt" $?
  $PY $GRADE --input $o/ossie.yaml --returned $o/back.ossie.yaml --converter dbt --diagnostics $o/roundtrip.diagnostics.txt --json > $o/grade.dbt.json 2>&1

  # Ossie to Databricks metric views, as files, and one compiled query per metric
  mkdir -p $o/databricks/queries
  $DBX deploy $o/ossie.yaml -o $o/databricks --catalog demo --schema acme 2> $o/databricks/deploy.log; rc "$p databricks deploy" $?
  for q in queries/$p/*.json; do
    m=$(basename "$q" .json)
    $DBX compile-wide-table-query $o/ossie.yaml --query "$q" -o $o/databricks/queries/$m.sql 2> $o/databricks/queries/$m.log; rc "$p databricks query $m" $?
  done

  # Ossie to a Power BI model.bim with a per-object report, then back to Ossie and to dbt
  mkdir -p $o/powerbi
  $MS export -i $o/ossie.yaml -o $o/powerbi/model.bim --report $o/powerbi/export.report.json 2> $o/powerbi/export.log; rc "$p powerbi export" $?
  $MS import -i $o/powerbi/model.bim -o $o/powerbi/back.ossie.yaml --translate-dax --report $o/powerbi/import.report.json 2> $o/powerbi/import.log; rc "$p powerbi import" $?
  $PY $GRADE --input $o/ossie.yaml --returned $o/powerbi/back.ossie.yaml --converter microsoft --diagnostics $o/powerbi/export.log > $o/grade.microsoft.txt 2>&1; rc "$p grade microsoft" $?
  $DBT ossie-to-msi -i $o/powerbi/back.ossie.yaml -o $o/powerbi/back.semantic_manifest.json 2> $o/powerbi/back.ossie-to-msi.log; rc "$p powerbi back to dbt" $?

  # dbt-core's own osi_document.json (Ossie 0.1.1): the Power BI export accepts it;
  # the other two converters run to record the refusal
  mkdir -p $o/dbtcore
  $MS export -i in/$p.osi_document.json -o $o/dbtcore/model.bim --report $o/dbtcore/export.report.json 2> $o/dbtcore/export.log; rc "$p dbtcore powerbi export" $?
  $DBT ossie-to-msi -i in/$p.osi_document.json -o $o/dbtcore/back.semantic_manifest.json 2> $o/dbtcore/ossie-to-msi.log; rc "$p dbtcore ossie-to-msi" $?
  $DBX deploy in/$p.osi_document.json -o $o/dbtcore/databricks --catalog demo --schema acme 2> $o/dbtcore/deploy.log; rc "$p dbtcore databricks deploy" $?

  # The dbt round trip again at converters main
  m=out/main/$p
  $DBT_MAIN msi-to-ossie -i in/$p.semantic_manifest.json -o $m/ossie.yaml --model-name acme_$p 2> $m/msi-to-ossie.log; rc "main $p msi-to-ossie" $?
  $DBT_MAIN ossie-to-msi -i $m/ossie.yaml -o $m/back.semantic_manifest.json 2> $m/ossie-to-msi.log; rc "main $p ossie-to-msi" $?
  $DBT_MAIN msi-to-ossie -i $m/back.semantic_manifest.json -o $m/back.ossie.yaml --model-name acme_$p 2> $m/back.msi-to-ossie.log; rc "main $p back msi-to-ossie" $?
  diff -u $o/ossie.yaml $m/ossie.yaml > $m/ossie.pin-vs-main.diff
done

# Definition diff: the two layers against each other, and each against its round trips
$PY defdiff.py layers > out/defdiff-layers.txt 2>&1; rc "defdiff layers" $?
$PY defdiff.py trips > out/defdiff-trips.txt 2>&1; rc "defdiff trips" $?

# Tracebacks name files by absolute path; shorten this checkout's to a relative one
# so the outputs do not depend on where the repository was cloned.
grep -rl "$here/" out | while read -r f; do
  sed -i.bak "s#$here/##g" "$f" && rm "$f.bak"
done

cat out/exit-codes.txt
