import Link from 'next/link';
import { ArrowUpRight } from 'lucide-react';
import { EXTERNAL_LINK_FOCUS_CLASS, OpensInNewTabHint } from '@/components/links/opens-in-new-tab';
import { GITHUB_REPOSITORY, githubBlobMain, githubTreeMain } from '@/lib/landing/dist-loop-links';
import { TEMPLATE_CTA_IDS } from '@/lib/telemetry/homepage-cta-ids';
import { cn } from '@/lib/utils';

const CLONE_COMMAND = `git clone ${GITHUB_REPOSITORY} && cd asap-protocol && uv sync`;

const TEMPLATES: {
  name: string;
  description: string;
  /** The shell command that runs the template, or a note when no single command does. */
  run: { command: string } | { note: string };
  href: string;
  dataCta: string;
}[] = [
  {
    name: 'Echo agent',
    description: 'The smallest ASAP agent. A client sends it a task and gets the input back.',
    run: { command: 'uv run python -m asap.examples.run_demo' },
    href: githubBlobMain('src/asap/examples/echo_agent.py'),
    dataCta: TEMPLATE_CTA_IDS.echo,
  },
  {
    name: 'OpenClaw assistant',
    description: 'Gives an OpenClaw assistant tools to find and call ASAP agents.',
    run: { note: 'Follow the guide. It adds ASAP to OpenClaw as an MCP server.' },
    href: githubBlobMain('docs/guides/openclaw-integration.md'),
    dataCta: TEMPLATE_CTA_IDS.openclaw,
  },
  {
    name: 'OpenAPI agent',
    description: 'Turns the operations of an OpenAPI file into skills that agents can call.',
    run: { command: 'uv run --extra openapi python examples/openapi_petstore/main.py' },
    href: githubTreeMain('examples/openapi_petstore'),
    dataCta: TEMPLATE_CTA_IDS.openapi,
  },
  {
    name: 'Workflow connector',
    description: 'Exposes the API of a workflow tool, such as n8n, as agent skills.',
    run: { command: 'uv run --extra openapi python examples/workflow_asap_connector/main.py' },
    href: githubTreeMain('examples/workflow_asap_connector'),
    dataCta: TEMPLATE_CTA_IDS.workflow,
  },
  {
    name: 'Protected MCP server',
    description: 'Runs a protected MCP tool only for an agent that has a grant for it.',
    run: { command: 'uv run python examples/mcp_auth_bridge/client.py' },
    href: githubTreeMain('examples/mcp_auth_bridge'),
    dataCta: TEMPLATE_CTA_IDS.mcp,
  },
  {
    name: 'Human approval',
    description: 'The agent asks a person before it acts. You approve or decline in the terminal.',
    run: { command: 'uv run python -m asap.examples.a2h_approval' },
    href: githubBlobMain('src/asap/examples/a2h_approval.py'),
    dataCta: TEMPLATE_CTA_IDS.approval,
  },
  {
    name: 'A2A gateway',
    description: 'Serves an ASAP agent to A2A v1.0 clients, with a signed Agent Card.',
    run: { command: 'uv run --extra mcp python -m examples.a2a_gateway.smoke' },
    href: githubTreeMain('examples/a2a_gateway'),
    dataCta: TEMPLATE_CTA_IDS.a2a,
  },
  {
    name: 'Streaming agent',
    description: 'Sends its answer word by word. Listens on port 8002.',
    run: { command: 'uv run python -m asap.examples.streaming_agent' },
    href: githubBlobMain('src/asap/examples/streaming_agent.py'),
    dataCta: TEMPLATE_CTA_IDS.streaming,
  },
];

export function TemplatesSection() {
  return (
    <section
      id="templates"
      aria-labelledby="templates-heading"
      className="w-full scroll-mt-16 bg-zinc-950 py-20"
    >
      <div className="container mx-auto max-w-5xl px-4 md:px-6">
        <h2
          id="templates-heading"
          className="text-3xl font-bold tracking-tight text-white sm:text-4xl"
        >
          Templates
        </h2>
        <p className="mt-4 max-w-[60ch] text-zinc-400">
          Working code that you can run, read, and change. You need Python 3.13 and uv. Clone the
          repository once:
        </p>
        <code className="mt-4 block font-mono text-sm break-words text-zinc-300">
          {CLONE_COMMAND}
        </code>

        <ul className="mt-10 divide-y divide-zinc-800 border-y border-zinc-800">
          {TEMPLATES.map(({ name, description, run, href, dataCta }) => (
            <li
              key={name}
              className="grid gap-x-10 gap-y-3 py-5 md:grid-cols-[minmax(0,5fr)_minmax(0,6fr)]"
            >
              <div>
                <h3 className="font-semibold">
                  <Link
                    href={href}
                    data-cta={dataCta}
                    target="_blank"
                    rel="noopener noreferrer"
                    className={cn(
                      'group inline-flex items-center gap-1.5 rounded-sm text-white transition-colors hover:text-indigo-300',
                      EXTERNAL_LINK_FOCUS_CLASS
                    )}
                  >
                    {name}
                    <OpensInNewTabHint />
                    <ArrowUpRight
                      className="h-4 w-4 text-zinc-500 transition-colors group-hover:text-indigo-300"
                      aria-hidden
                    />
                  </Link>
                </h3>
                <p className="mt-1 text-sm text-zinc-400">{description}</p>
              </div>
              {'command' in run ? (
                <code className="self-center font-mono text-sm break-words text-zinc-300">
                  {run.command}
                </code>
              ) : (
                <p className="self-center text-sm text-zinc-400">{run.note}</p>
              )}
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
