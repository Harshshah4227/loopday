#!/bin/sh
# Stamp styles.css and main.js links with a content hash so browsers fetch fresh copies after each push.
# Covers the home page and the legal/support pages (which link ../styles.css).
cd "$(dirname "$0")"
c=$(shasum styles.css | cut -c1-8); j=$(shasum main.js | cut -c1-8)
sed -i '' -E "s#href=\"styles\.css(\?v=[a-z0-9]+)?\"#href=\"styles.css?v=$c\"#; s#src=\"main\.js(\?v=[a-z0-9]+)?\"#src=\"main.js?v=$j\"#" index.html
for f in support/index.html privacy-policy/index.html terms-of-service/index.html refund-policy/index.html; do
  [ -f "$f" ] && sed -i '' -E "s#href=\"\.\./styles\.css(\?v=[a-z0-9]+)?\"#href=\"../styles.css?v=$c\"#" "$f"
done
grep -n 'styles.css\|main.js' index.html */index.html
