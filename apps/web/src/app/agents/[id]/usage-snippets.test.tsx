import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';

import { UsageSnippets } from './usage-snippets';

const URN = 'urn:asap:agent:demo';

/** The snippets must name real packages and exports, so the tests read them from the source. */
const repoFile = (path: string) => readFileSync(resolve(process.cwd(), '../..', path), 'utf8');

function snippetText(tab: string): string {
  fireEvent.mouseDown(screen.getByRole('tab', { name: tab }), { button: 0 });
  return screen.getByRole('tabpanel').textContent ?? '';
}

describe('UsageSnippets', () => {
  it.each(['LangChain', 'LlamaIndex', 'CrewAI', 'SmolAgents', 'PydanticAI'])(
    '%s installs an extra and imports a name that the Python package has',
    (tab) => {
      render(<UsageSnippets agentId={URN} endpoint="https://agent.test/asap" />);
      const text = snippetText(tab);
      const [, extra] = text.match(/pip install "asap-protocol\[(\w+)\]"/) ?? [];
      const [, module, name] = text.match(/from (asap\.[\w.]+) import (\w+)/) ?? [];

      expect(repoFile('pyproject.toml')).toContain(`\n${extra} = [`);
      expect(repoFile(`src/${module.replaceAll('.', '/')}.py`)).toMatch(
        new RegExp(`^(class|def) ${name}\\(|^class ${name}:`, 'm')
      );
      expect(text).toContain(`${name}("${URN}"`);
    }
  );

  it('Node.js installs the published client and imports names that it exports', () => {
    render(<UsageSnippets agentId={URN} endpoint="https://agent.test/asap" />);
    const text = snippetText('Node.js');
    const client = JSON.parse(repoFile('packages/typescript/client/package.json')) as {
      name: string;
    };
    const names = text.match(/import {([^}]+)}/)?.[1].match(/\w+/g) ?? [];

    expect(text).toContain(`npm install ${client.name}\n`);
    expect(text).toContain(`from '${client.name}'`);
    expect(names.length).toBeGreaterThan(0);
    for (const name of names) {
      expect(repoFile('packages/typescript/client/src/index.ts')).toMatch(
        new RegExp(`\\b${name}\\b`)
      );
    }
    expect(text).toContain("new URL('https://agent.test')");
  });

  it('shows an MCP client configuration that is valid JSON', () => {
    render(<UsageSnippets agentId={URN} endpoint="https://agent.test/asap" />);
    const text = snippetText('MCP');
    expect(JSON.parse(text.slice(text.indexOf('{')))).toEqual({
      mcpServers: {
        'asap-agent-demo': {
          command: 'uvx',
          args: [
            '--python',
            '3.13',
            '--from',
            'asap-protocol[mcp]',
            'asap-mcp-server',
            '--whitelist-urns',
            URN,
          ],
          env: { ASAP_CA_PUBLIC_KEY: '...' },
        },
      },
    });
  });

  it('copies the OpenClaw command as shown', async () => {
    const writeText = vi.fn().mockResolvedValue(undefined);
    vi.stubGlobal('navigator', { ...navigator, clipboard: { writeText } });
    render(<UsageSnippets agentId={URN} endpoint="https://agent.test/asap" />);
    const shown = snippetText('OpenClaw');
    fireEvent.click(screen.getByRole('button', { name: 'Copy snippet' }));
    expect(await screen.findByRole('button', { name: 'Copied' })).toBeInTheDocument();
    expect(writeText).toHaveBeenCalledWith(shown);
    vi.unstubAllGlobals();
  });
});
