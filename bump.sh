#!/bin/sh
# Stamp styles.css and main.js links with a content hash so browsers fetch fresh copies after each push.
cd "$(dirname "$0")"
c=$(shasum styles.css | cut -c1-8); j=$(shasum main.js | cut -c1-8)
sed -i '' -E "s#href=\"styles\.css(\?v=[a-z0-9]+)?\"#href=\"styles.css?v=$c\"#; s#src=\"main\.js(\?v=[a-z0-9]+)?\"#src=\"main.js?v=$j\"#" index.html
grep -n 'styles.css\|main.js' index.html
