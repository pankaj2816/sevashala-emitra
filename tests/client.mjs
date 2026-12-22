import { readFileSync } from 'node:fs';
// Shop settings the demo storage expects, taken from the built Config.gs.
export const client = readFileSync('apps-script/Config.gs', 'utf8') +
  "\nconst CLIENT_SHOP = CLIENT.shop, CLIENT_DEMO_PIN = '123456', CLIENT_ID_PREFIX = CLIENT.idPrefix;\n";
