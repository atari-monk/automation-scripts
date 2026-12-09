#!/bin/bash

read -p "Enter filename: " name

docs_name="${name// /-}"
src_name="${name// /_}"

touch "docs/$docs_name.md"
touch "src/$src_name.py"

echo "# $name" > "docs/$docs_name.md"