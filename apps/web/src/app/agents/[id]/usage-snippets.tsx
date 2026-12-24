'use client';

import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Code2, Copy, Check } from 'lucide-react';
import { useCallback, useRef, useState } from 'react';

interface UsageSnippetsProps {
    agentId: string;
    endpoint?: string;
}

const agentSlug = (id: string) => id?.split(':').pop() ?? 'agent';

/** The TypeScript client takes the agent root URL, not its `/asap` endpoint. */
const agentBaseUrl = (endpoint = 'https://agent.example.com'): string => endpoint.replace(/\/asap\/?$/, '');

/** The Python SDK refuses every agent when this variable is not set. */
const caKeyLines = (
    <>
        <span className="text-zinc-500"># Base64 public key of the CA that signs agent manifests</span>{'\n'}
        <span className="text-indigo-400">export</span> ASAP_CA_PUBLIC_KEY=<span className="text-emerald-300">&quot;...&quot;</span>{'\n\n'}
    </>
);

export function UsageSnippets({ agentId, endpoint }: UsageSnippetsProps) {
    const [openclawCopied, setOpenclawCopied] = useState(false);
    const openclawSnippetRef = useRef<HTMLPreElement>(null);

    const copyOpenclawSnippet = useCallback(async () => {
        await navigator.clipboard.writeText(openclawSnippetRef.current?.textContent ?? '');
        setOpenclawCopied(true);
        setTimeout(() => setOpenclawCopied(false), 2000);
    }, []);

    return (
        <Card id="integration" className="scroll-mt-24 border-indigo-500/20 shadow-sm shadow-indigo-500/5">
            <CardHeader className="pb-3">
                <CardTitle className="text-lg flex items-center gap-2">
                    <Code2 className="w-5 h-5 text-indigo-400" />
                    Usage Snippets
                </CardTitle>
                <CardDescription>
                    Connect to this agent using your favorite framework.
                </CardDescription>
            </CardHeader>
            <CardContent>
                <Tabs defaultValue="node" className="w-full gap-0">
                    <TabsList className="flex flex-wrap h-auto w-full justify-start gap-x-5 gap-y-4 p-2">
                        <TabsTrigger value="node" className="flex-grow sm:flex-grow-0">Node.js</TabsTrigger>
                        <TabsTrigger value="langchain">LangChain</TabsTrigger>
                        <TabsTrigger value="llamaindex">LlamaIndex</TabsTrigger>
                        <TabsTrigger value="crewai">CrewAI</TabsTrigger>
                        <TabsTrigger value="smolagents">SmolAgents</TabsTrigger>
                        <TabsTrigger value="pydanticai">PydanticAI</TabsTrigger>
                        <TabsTrigger value="openclaw">OpenClaw</TabsTrigger>
                        <TabsTrigger value="mcp">MCP</TabsTrigger>
                    </TabsList>

                    <TabsContent value="node" className="mt-6 sm:mt-7">
                        <div className="group relative rounded-md bg-zinc-950 p-4 font-mono text-sm text-zinc-300 border border-zinc-800 overflow-x-auto">
                            <pre className="leading-relaxed">
                                <span className="text-zinc-500"># 1. Install the client</span>{'\n'}
                                <span className="text-indigo-400">npm</span> install @asap-protocol/client{'\n\n'}
                                <span className="text-zinc-500"># 2. Identify your agent and list what this agent can do</span>{'\n'}
                                <span className="text-purple-400">import</span> {'{'}{'\n'}
                                {'  '}createAgent, createHost, listCapabilities, MemoryStorage,{'\n'}
                                {'}'} <span className="text-purple-400">from</span> <span className="text-emerald-300">&apos;@asap-protocol/client&apos;</span>;{'\n\n'}
                                <span className="text-purple-400">const</span> provider = <span className="text-purple-400">new</span> URL(<span className="text-emerald-300">&apos;{agentBaseUrl(endpoint)}&apos;</span>);{'\n'}
                                <span className="text-purple-400">const</span> host = <span className="text-purple-400">await</span> createHost({'{'} storage: <span className="text-purple-400">new</span> MemoryStorage() {'}'});{'\n'}
                                <span className="text-purple-400">const</span> me = <span className="text-purple-400">await</span> createAgent(host, {'{'} mode: <span className="text-emerald-300">&apos;delegated&apos;</span> {'}'});{'\n\n'}
                                <span className="text-purple-400">const</span> agentJwt = <span className="text-purple-400">await</span> me.signAgentJwt({'{'} aud: provider.origin {'}'});{'\n'}
                                <span className="text-purple-400">const</span> {'{'} capabilities {'}'} = <span className="text-purple-400">await</span> listCapabilities(provider, {'{'} agentJwt {'}'});
                            </pre>
                        </div>
                    </TabsContent>

                    <TabsContent value="langchain" className="mt-6 sm:mt-7">
                        <div className="group relative rounded-md bg-zinc-950 p-4 font-mono text-sm text-zinc-300 border border-zinc-800 overflow-x-auto">
                            <pre className="leading-relaxed">
                                <span className="text-zinc-500"># 1. Install the integration</span>{'\n'}
                                <span className="text-indigo-400">pip</span> install <span className="text-emerald-300">&quot;asap-protocol[langchain]&quot;</span>{'\n'}
                                {caKeyLines}
                                <span className="text-zinc-500"># 2. Wrap the agent as a tool</span>{'\n'}
                                <span className="text-purple-400">from</span> asap.integrations.langchain <span className="text-purple-400">import</span> LangChainAsapTool{'\n\n'}
                                asap_tool = LangChainAsapTool(<span className="text-emerald-300">&quot;{agentId}&quot;</span>, name=<span className="text-emerald-300">&quot;{agentSlug(agentId)}&quot;</span>){'\n\n'}
                                <span className="text-zinc-500"># 3. Give the tool to your chat model</span>{'\n'}
                                llm_with_tools = llm.bind_tools([asap_tool])
                            </pre>
                        </div>
                    </TabsContent>

                    <TabsContent value="llamaindex" className="mt-6 sm:mt-7">
                        <div className="group relative rounded-md bg-zinc-950 p-4 font-mono text-sm text-zinc-300 border border-zinc-800 overflow-x-auto">
                            <pre className="leading-relaxed">
                                <span className="text-zinc-500"># 1. Install the integration</span>{'\n'}
                                <span className="text-indigo-400">pip</span> install <span className="text-emerald-300">&quot;asap-protocol[llamaindex]&quot;</span>{'\n'}
                                {caKeyLines}
                                <span className="text-zinc-500"># 2. Wrap the agent as a tool</span>{'\n'}
                                <span className="text-purple-400">from</span> asap.integrations.llamaindex <span className="text-purple-400">import</span> LlamaIndexAsapTool{'\n\n'}
                                asap_tool = LlamaIndexAsapTool(<span className="text-emerald-300">&quot;{agentId}&quot;</span>){'\n\n'}
                                <span className="text-zinc-500"># 3. Call the agent</span>{'\n'}
                                result = asap_tool.call(input={'{'}<span className="text-emerald-300">&quot;query&quot;</span>: <span className="text-emerald-300">&quot;Your query&quot;</span>{'}'})
                            </pre>
                        </div>
                    </TabsContent>

                    <TabsContent value="crewai" className="mt-6 sm:mt-7">
                        <div className="group relative rounded-md bg-zinc-950 p-4 font-mono text-sm text-zinc-300 border border-zinc-800 overflow-x-auto">
                            <pre className="leading-relaxed">
                                <span className="text-zinc-500"># 1. Install the integration</span>{'\n'}
                                <span className="text-indigo-400">pip</span> install <span className="text-emerald-300">&quot;asap-protocol[crewai]&quot;</span>{'\n'}
                                {caKeyLines}
                                <span className="text-zinc-500"># 2. Wrap the agent as a tool</span>{'\n'}
                                <span className="text-purple-400">from</span> crewai <span className="text-purple-400">import</span> Agent{'\n'}
                                <span className="text-purple-400">from</span> asap.integrations.crewai <span className="text-purple-400">import</span> CrewAIAsapTool{'\n\n'}
                                asap_tool = CrewAIAsapTool(<span className="text-emerald-300">&quot;{agentId}&quot;</span>){'\n\n'}
                                <span className="text-zinc-500"># 3. Give the tool to a crew member</span>{'\n'}
                                researcher = Agent({'\n'}
                                {'    '}role=<span className="text-emerald-300">&quot;Researcher&quot;</span>,{'\n'}
                                {'    '}goal=<span className="text-emerald-300">&quot;Answer the question&quot;</span>,{'\n'}
                                {'    '}backstory=<span className="text-emerald-300">&quot;You delegate work to ASAP agents.&quot;</span>,{'\n'}
                                {'    '}tools=[asap_tool],{'\n'}
                                )
                            </pre>
                        </div>
                    </TabsContent>

                    <TabsContent value="smolagents" className="mt-6 sm:mt-7">
                        <div className="group relative rounded-md bg-zinc-950 p-4 font-mono text-sm text-zinc-300 border border-zinc-800 overflow-x-auto">
                            <pre className="leading-relaxed">
                                <span className="text-zinc-500"># 1. Install the integration</span>{'\n'}
                                <span className="text-indigo-400">pip</span> install <span className="text-emerald-300">&quot;asap-protocol[smolagents]&quot;</span>{'\n'}
                                {caKeyLines}
                                <span className="text-zinc-500"># 2. Wrap the agent as a tool</span>{'\n'}
                                <span className="text-purple-400">from</span> smolagents <span className="text-purple-400">import</span> CodeAgent{'\n'}
                                <span className="text-purple-400">from</span> asap.integrations.smolagents <span className="text-purple-400">import</span> SmolAgentsAsapTool{'\n\n'}
                                asap_tool = SmolAgentsAsapTool(<span className="text-emerald-300">&quot;{agentId}&quot;</span>){'\n\n'}
                                <span className="text-zinc-500"># 3. Give the tool to an agent</span>{'\n'}
                                agent = CodeAgent(tools=[asap_tool], model=model)
                            </pre>
                        </div>
                    </TabsContent>

                    <TabsContent value="pydanticai" className="mt-6 sm:mt-7">
                        <div className="group relative rounded-md bg-zinc-950 p-4 font-mono text-sm text-zinc-300 border border-zinc-800 overflow-x-auto">
                            <pre className="leading-relaxed">
                                <span className="text-zinc-500"># 1. Install the integration</span>{'\n'}
                                <span className="text-indigo-400">pip</span> install <span className="text-emerald-300">&quot;asap-protocol[pydanticai]&quot;</span>{'\n'}
                                {caKeyLines}
                                <span className="text-zinc-500"># 2. Give the agent to PydanticAI as a tool</span>{'\n'}
                                <span className="text-purple-400">from</span> pydantic_ai <span className="text-purple-400">import</span> Agent{'\n'}
                                <span className="text-purple-400">from</span> asap.integrations.pydanticai <span className="text-purple-400">import</span> asap_tool_for_urn{'\n\n'}
                                asap_tool = asap_tool_for_urn(<span className="text-emerald-300">&quot;{agentId}&quot;</span>, name=<span className="text-emerald-300">&quot;{agentSlug(agentId)}&quot;</span>){'\n'}
                                agent = Agent(<span className="text-emerald-300">&quot;openai:gpt-4o&quot;</span>, tools=[asap_tool]){'\n\n'}
                                result = agent.run_sync(<span className="text-emerald-300">&quot;Use the tool to solve this task&quot;</span>)
                            </pre>
                        </div>
                    </TabsContent>

                    <TabsContent value="openclaw" className="mt-6 sm:mt-7">
                        <div className="group relative rounded-md bg-zinc-950 p-4 font-mono text-sm text-zinc-300 border border-zinc-800 overflow-x-auto">
                            <Button
                                variant="ghost"
                                size="icon"
                                className="absolute right-2 top-2 h-8 w-8 text-zinc-400 hover:text-zinc-200"
                                onClick={copyOpenclawSnippet}
                                aria-label={openclawCopied ? 'Copied' : 'Copy snippet'}
                            >
                                {openclawCopied ? <Check className="h-4 w-4" /> : <Copy className="h-4 w-4" />}
                            </Button>
                            <pre ref={openclawSnippetRef} className="leading-relaxed pr-10">
                                <span className="text-zinc-500"># Add this agent to OpenClaw as an MCP tool.</span>{'\n'}
                                <span className="text-zinc-500"># The key is the base64 public key of the CA that signs agent manifests.</span>{'\n'}
                                <span className="text-indigo-400">openclaw</span> mcp add asap{' \\\n'}
                                {'  '}--command uvx --connect-timeout 60{' \\\n'}
                                {'  '}--env ASAP_CA_PUBLIC_KEY=<span className="text-emerald-300">&quot;...&quot;</span>{' \\\n'}
                                {'  '}--arg --python --arg 3.13 --arg --from --arg <span className="text-emerald-300">&quot;asap-protocol[mcp]&quot;</span>{' \\\n'}
                                {'  '}--arg asap-mcp-server{' \\\n'}
                                {'  '}--arg --whitelist-urns --arg <span className="text-emerald-300">&quot;{agentId}&quot;</span>{'\n\n'}
                                <span className="text-zinc-500"># Check that OpenClaw sees the ASAP tools</span>{'\n'}
                                <span className="text-indigo-400">openclaw</span> mcp probe asap
                            </pre>
                        </div>
                    </TabsContent>

                    <TabsContent value="mcp" className="mt-6 sm:mt-7">
                        <div className="group relative rounded-md bg-zinc-950 p-4 font-mono text-sm text-zinc-300 border border-zinc-800 overflow-x-auto">
                            <pre className="leading-relaxed">
                                <span className="text-zinc-500"># Use ASAP Protocol as an MCP Server (e.g. Claude Desktop)</span>{'\n'}
                                <span className="text-zinc-500"># Add to your claude_desktop_config.json. The key is the base64</span>{'\n'}
                                <span className="text-zinc-500"># public key of the CA that signs agent manifests:</span>{'\n'}
                                {'{'}{'\n'}
                                {'  '}<span className="text-emerald-300">&quot;mcpServers&quot;</span>: {'{'}{'\n'}
                                {'    '}<span className="text-emerald-300">&quot;asap-agent-{agentSlug(agentId)}&quot;</span>: {'{'}{'\n'}
                                {'      '}<span className="text-emerald-300">&quot;command&quot;</span>: <span className="text-emerald-300">&quot;uvx&quot;</span>,{'\n'}
                                {'      '}<span className="text-emerald-300">&quot;args&quot;</span>: [{'\n'}
                                {'        '}<span className="text-emerald-300">&quot;--python&quot;</span>, <span className="text-emerald-300">&quot;3.13&quot;</span>, <span className="text-emerald-300">&quot;--from&quot;</span>, <span className="text-emerald-300">&quot;asap-protocol[mcp]&quot;</span>,{'\n'}
                                {'        '}<span className="text-emerald-300">&quot;asap-mcp-server&quot;</span>, <span className="text-emerald-300">&quot;--whitelist-urns&quot;</span>, <span className="text-emerald-300">&quot;{agentId}&quot;</span>{'\n'}
                                {'      '}],{'\n'}
                                {'      '}<span className="text-emerald-300">&quot;env&quot;</span>: {'{'} <span className="text-emerald-300">&quot;ASAP_CA_PUBLIC_KEY&quot;</span>: <span className="text-emerald-300">&quot;...&quot;</span> {'}'}{'\n'}
                                {'    '}{'}'}{'\n'}
                                {'  '}{'}'}{'\n'}
                                {'}'}
                            </pre>
                        </div>
                    </TabsContent>
                </Tabs>
            </CardContent>
        </Card>
    );
}
