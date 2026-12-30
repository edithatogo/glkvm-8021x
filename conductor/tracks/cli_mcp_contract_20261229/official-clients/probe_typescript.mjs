/** Official TypeScript SDK probe: legacy metadata and an empty device list only. */
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdtempSync, readFileSync, realpathSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { isDeepStrictEqual } from 'node:util';

const NAMES = [
  'kvm_list_devices', 'kvm_status', 'kvm_screenshot', 'kvm_ocr', 'kvm_find_text',
  'kvm_wait_for_text', 'kvm_wait_for_change', 'kvm_paste', 'kvm_keystroke',
  'kvm_key_hold', 'kvm_key_release', 'kvm_mouse', 'kvm_wol', 'kvm_msd',
].sort();
const EMPTY = { devices: [] };
class ProbeError extends Error {}
function requireValue(condition, category = 'contract') {
  if (!condition) throw new ProbeError(category);
}
function digest(path) {
  return createHash('sha256').update(readFileSync(path)).digest('hex');
}

async function main() {
  requireValue(process.argv.length === 5, 'arguments');
  const binary = realpathSync(process.argv[2]);
  const expected = process.argv[3];
  requireValue(/^[a-f0-9]{64}$/.test(expected) && digest(binary) === expected, 'integrity');
  const schemaPath = realpathSync(process.argv[4]);
  const schema = JSON.parse(readFileSync(schemaPath, 'utf8'));
  // The SDK merges a default allowlist even when env={} is supplied.
  for (const key of Object.keys(process.env)) delete process.env[key];
  process.env.LC_ALL = 'C';
  const { Client, LATEST_PROTOCOL_VERSION } = await import('@modelcontextprotocol/client');
  const { StdioClientTransport } = await import('@modelcontextprotocol/client/stdio');
  const { AjvJsonSchemaValidator } = await import('@modelcontextprotocol/client/validators/ajv');
  const entry = fileURLToPath(import.meta.resolve('@modelcontextprotocol/client'));
  const installed = JSON.parse(readFileSync(resolve(dirname(entry), '..', 'package.json'), 'utf8'));
  requireValue(installed.version === '2.6.0', 'dependency');
  const directory = mkdtempSync(join(tmpdir(), 'q07-metadata-'));
  const config = join(directory, 'empty.toml');
  let negotiated;
  try {
    writeFileSync(config, 'schema_version = 1\ndevices = []\n', { mode: 0o600 });
    const cli = spawnSync(binary, ['--config', config, 'list', '--json'], {
      cwd: directory, env: {}, encoding: 'utf8', timeout: 5000, maxBuffer: 1024 * 1024,
      shell: false,
    });
    requireValue(!cli.error && cli.status === 0 && cli.stderr === '');
    requireValue(isDeepStrictEqual(JSON.parse(cli.stdout), {
      schemaVersion: 'ipkvm-cli/v1', operation: 'device.list', outcome: 'success', data: EMPTY,
    }));
    const client = new Client({ name: 'q07-metadata-fixture', version: '1.0.0' }, {
      capabilities: {}, versionNegotiation: { mode: 'legacy' }, listMaxPages: 1,
      logger: {},
    });
    const transport = new StdioClientTransport({
      command: binary, args: ['--config', config, 'mcp'], cwd: directory,
      env: {}, stderr: 'pipe', maxBufferSize: 1024 * 1024,
    });
    let stderrBytes = 0;
    transport.stderr.on('data', chunk => { stderrBytes += chunk.length; });
    const controller = new AbortController();
    const deadline = setTimeout(() => controller.abort(), 15000);
    const options = { timeout: 3000, signal: controller.signal };
    try {
      await client.connect(transport, options);
      negotiated = client.getNegotiatedProtocolVersion();
      requireValue(negotiated === '2024-11-05' && client.getProtocolEra() === 'legacy');
      requireValue(client.getServerVersion()?.name === 'ipkvm-rs');
      requireValue(isDeepStrictEqual(await client.ping(options), {}));
      // refresh guarantees both calls reach the child; one-page cap forbids hidden pagination.
      const first = await client.listTools(undefined, { ...options, cacheMode: 'refresh' });
      requireValue(first.nextCursor === undefined);
      const second = await client.listTools(undefined, { ...options, cacheMode: 'refresh' });
      requireValue(second.nextCursor === undefined && isDeepStrictEqual(first, second));
      requireValue(first.tools.length === 14 &&
        isDeepStrictEqual(first.tools.map(tool => tool.name).sort(), NAMES));
      for (const tool of first.tools) {
        // Fresh provider avoids cross-schema $id cache reuse. SDK compilation is not meta-validation.
        new AjvJsonSchemaValidator().getValidator(tool.inputSchema);
        if (tool.outputSchema) new AjvJsonSchemaValidator().getValidator(tool.outputSchema);
      }
      const definition = first.tools.find(tool => tool.name === 'kvm_list_devices');
      requireValue(isDeepStrictEqual(definition.outputSchema, schema));
      const result = await client.callTool({ name: 'kvm_list_devices', arguments: {} },
        { ...options, toolDefinition: definition });
      requireValue(result.isError === false);
      requireValue(new AjvJsonSchemaValidator().getValidator(schema)(result.structuredContent).valid);
      requireValue(isDeepStrictEqual(result.structuredContent, EMPTY));
      requireValue(result.content.length === 1 && result.content[0].type === 'text');
      requireValue(isDeepStrictEqual(JSON.parse(result.content[0].text), EMPTY));
    } finally {
      clearTimeout(deadline);
      await client.close();
    }
    requireValue(stderrBytes === 0, 'stderr');
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
  requireValue(digest(binary) === expected, 'integrity');
  const sources = {};
  for (const name of ['@modelcontextprotocol/client', '@modelcontextprotocol/client/stdio',
    '@modelcontextprotocol/client/validators/ajv']) {
    sources[name] = digest(fileURLToPath(import.meta.resolve(name)));
  }
  const receipt = {
    schema_version: 1, sdk: '@modelcontextprotocol/client', sdk_version: installed.version,
    node: process.version, system: process.platform, machine: process.arch,
    binary_sha256: expected, schema_sha256: digest(schemaPath),
    probe_sha256: digest(fileURLToPath(import.meta.url)), sdk_selected_source_files_sha256: sources,
    preferred_protocol: LATEST_PROTOCOL_VERSION, negotiated_protocol: negotiated,
    tool_count: 14, stable_tool_list: true, catalogue_requests: 2,
    schema_scope: 'SDK schema compilation and empty result validation; schema meta-validation disabled upstream',
    cli_mcp_data_equal: true, stderr_empty: true, device_operations: false,
    modern_mcp_qualified: false, operational_interoperability_qualified: false,
    request_timeout_seconds: 3, sequence_deadline_seconds: 15,
    execution_class: 'caller_must_bind_source_environment_and_hosted_or_local_receipt',
  };
  process.stdout.write(JSON.stringify(receipt, null, 2) + '\n');
}

try {
  await main();
} catch (error) {
  const category = error instanceof ProbeError ? error.message : 'contract';
  process.stderr.write(`metadata probe failed: ${category}\n`);
  process.exitCode = 1;
}
