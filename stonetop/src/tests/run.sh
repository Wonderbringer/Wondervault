#!/bin/sh
# Runs every check against a copy of the site. Needs Node with Playwright, and Python 3.
# Nothing here touches the real Firebase project: accounts.js pretends to be the server, with the same rules as firestore.rules.
cd "$(dirname "$0")" || exit 1
export APP="$(mktemp -d)"; mkdir "$APP/shots"
cp ../../index.html ../../*.js "$APP/"; echo 'const FIREBASE=null;' > "$APP/config.js"
python3 fixtures.py "$APP/fx"
for t in accounts walkthrough wiki choices dice align slide home people story intro views; do echo "== $t"; node $t.js 2>&1 | grep -v '^ok' ; done
echo "Screenshots: $APP/shots"
