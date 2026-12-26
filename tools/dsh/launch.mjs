// Optional, one-process workaround for the unscoped alpha.4 MCP registry.
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {registerHooks} from 'node:module';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const expected = 'c561c3dd99dfcda1b79eb68801232f521583474ec8f35231253db259e7a3a75b';
const original = 'const owner = scopeOf(ctx) ?? ctx.root;';

export function adapt(bytes) {
  const text = Buffer.from(bytes).toString();
  if (createHash('sha256').update(bytes).digest('hex') !== expected ||
      text.split(original).length !== 2) {
    throw new Error('Unrecognized MCP plugin. Check compatibility before use.');
  }
  // Keep the existing duplicate-name check and disposal logic. All unscoped
  // servers in this process share one stable key in the plugin's WeakMap.
  return text.replace(original, 'const owner = scopeOf(ctx) ?? activeServerNames;');
}

if (process.argv[1] && pathToFileURL(resolve(process.argv[1])).href === import.meta.url) {
  const root = resolve(process.argv[2], 'node_modules/@deepseek-ai');
  for (const name of ['dsh', 'dsh-mcp-client']) {
    const pkg = JSON.parse(readFileSync(resolve(root, name, 'package.json')));
    if (pkg.name !== '@deepseek-ai/' + name || pkg.version !== '0.1.2-alpha.4')
      throw new Error('Expected DeepSeek Harness and MCP client 0.1.2-alpha.4.');
  }
  const cli = resolve(root, 'dsh/lib/bin.js');
  const plugin = pathToFileURL(resolve(root, 'dsh-mcp-client/lib/index.js'));
  adapt(readFileSync(plugin));
  registerHooks({
    resolve(name, context, next) {
      return name === '@deepseek-ai/dsh-mcp-client'
        ? {url: plugin.href, shortCircuit: true} : next(name, context);
    },
    load(url, context, next) {
      const result = next(url, context);
      return url === plugin.href ? {...result, source: adapt(result.source)} : result;
    }
  });
  process.argv.splice(1, 2, cli);
  await import(pathToFileURL(cli).href);
}
