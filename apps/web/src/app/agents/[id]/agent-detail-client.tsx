import type { RegistryAgent } from '@/types/registry';

import { AgentStatusBadge } from '@/components/agent/agent-status-badge';
import { Badge } from '@/components/ui/badge';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Separator } from '@/components/ui/separator';
import { ArrowLeft, Cpu, ExternalLink, ShieldAlert, ShieldCheck, Zap } from 'lucide-react';
import Link from 'next/link';
import { formatRegistryEnumLabel } from '@/lib/hardware-labels';
import { AgentConnectActions } from './agent-connect-actions';
import { UsageSnippets } from './usage-snippets';

interface AgentDetailClientProps {
    agent: RegistryAgent;
    isRevoked?: boolean;
}

import { isAllowedProxyUrl } from '@/lib/url-validator';

function safeAuthHref(url: unknown): string {
    if (typeof url !== 'string') return '#';
    return isAllowedProxyUrl(url).valid ? url : '#';
}

export function AgentDetailClient({ agent, isRevoked }: AgentDetailClientProps) {
    const agentEndpoint = agent.endpoints?.asap ?? (agent.endpoints as { http?: string })?.http;
    const protocolVersion = agent.capabilities?.asap_version ?? agent.version;
    const hasHardwareProfile =
        Boolean(agent.hardware_class) ||
        (Array.isArray(agent.hardware_io) && agent.hardware_io.length > 0);
    const hasInferenceProfile =
        Array.isArray(agent.inference_modes) && agent.inference_modes.length > 0;

    const renderBooleanBadge = (value: boolean | undefined | null, label: string) => {
        if (value === undefined || value === null) return null;
        return (
            <Badge variant={value ? "default" : "secondary"}>
                {label}: {value ? 'Yes' : 'No'}
            </Badge>
        );
    };

    return (
        <div className="space-y-8">
            <div>
                <Button variant="ghost" asChild className="-ml-4 mb-2">
                    <Link href="/browse" className="text-muted-foreground flex items-center">
                        <ArrowLeft className="mr-2 h-4 w-4" />
                        Back to Registry
                    </Link>
                </Button>

                <div className="flex flex-col md:flex-row md:items-start justify-between gap-4">
                    <div>
                        <div className="flex items-center gap-3">
                            <h1 className="text-3xl font-bold tracking-tight">{agent.name}</h1>
                            {isRevoked && (
                                <Badge variant="destructive" className="text-sm px-2 py-0.5">
                                    Revoked
                                </Badge>
                            )}
                        </div>
                        <p className="text-muted-foreground mt-2 max-w-2xl text-lg">
                            {agent.description}
                        </p>
                        <div className="flex flex-wrap items-center mt-4 gap-2">
                            <Badge variant="outline" className="text-xs font-mono py-1">
                                {agent.id}
                            </Badge>
                            {protocolVersion && (
                                <Badge variant="secondary" className="text-xs font-mono">
                                    ASAP {protocolVersion}
                                </Badge>
                            )}
                            {agent.built_with && (
                                <Badge variant="outline" className="text-xs">
                                    {agent.built_with}
                                </Badge>
                            )}
                            {agent.sla ? (
                                <Badge variant="default" className="bg-emerald-600 hover:bg-emerald-700 flex items-center gap-1">
                                    <ShieldCheck className="w-3 h-3" />
                                    Verified SLA
                                </Badge>
                            ) : null}
                            {agent.auth?.schemes && agent.auth.schemes.length > 0 ? (
                                <Badge variant="outline" className="flex items-center gap-1">
                                    <ShieldAlert className="w-3 h-3" />
                                    Auth Required
                                </Badge>
                            ) : null}
                            {agentEndpoint && <AgentStatusBadge endpoint={agentEndpoint} skipReachabilityCheck={agent.online_check === false} size="default" />}
                        </div>
                    </div>

                    <div className="flex flex-col gap-3 min-w-48 shrink-0">
                        <AgentConnectActions endpoint={agentEndpoint} />
                        <div>
                            <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground mb-1.5">
                                Endpoint URL
                            </p>
                            <div className="p-3 bg-muted/50 border rounded-md text-xs font-mono break-all selection:bg-indigo-500/30">
                                {agent.endpoints?.asap ?? (agent.endpoints as { http?: string })?.http}
                            </div>
                        </div>
                        {(agent.repository_url || agent.documentation_url) && (
                            <div className="flex flex-wrap gap-2">
                                {agent.repository_url && (
                                    <Button variant="outline" size="sm" className="text-xs" asChild>
                                        <a href={safeAuthHref(agent.repository_url)} target="_blank" rel="noopener noreferrer" className="flex items-center gap-1">
                                            <ExternalLink className="w-3 h-3" /> Repository
                                        </a>
                                    </Button>
                                )}
                                {agent.documentation_url && (
                                    <Button variant="outline" size="sm" className="text-xs" asChild>
                                        <a href={safeAuthHref(agent.documentation_url)} target="_blank" rel="noopener noreferrer" className="flex items-center gap-1">
                                            <ExternalLink className="w-3 h-3" /> Documentation
                                        </a>
                                    </Button>
                                )}
                            </div>
                        )}
                    </div>
                </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div className="md:col-span-2 space-y-6">
                    <UsageSnippets agentId={agent.id ?? ''} endpoint={agentEndpoint} />

                    <Card>
                        <CardHeader>
                            <CardTitle>Capabilities & Skills</CardTitle>
                            <CardDescription>
                                Discover what this agent can do via ASAP Protocol.
                                {protocolVersion ? (
                                    <> Negotiates protocol version {protocolVersion}.</>
                                ) : null}
                            </CardDescription>
                        </CardHeader>
                        <CardContent className="space-y-6">
                            <div className="flex flex-wrap gap-2 mb-4 cursor-default">
                                {renderBooleanBadge(agent.capabilities?.state_persistence, 'State Persistence')}
                                {renderBooleanBadge(agent.capabilities?.streaming, 'Streaming')}
                            </div>

                            {(hasHardwareProfile || hasInferenceProfile) && (
                                <>
                                    <Separator />
                                    <div className="grid gap-4 sm:grid-cols-2 pt-2">
                                        {hasHardwareProfile && (
                                            <div className="p-4 border rounded-lg bg-card/50 space-y-3">
                                                <div className="flex items-center gap-2">
                                                    <Cpu className="h-4 w-4 text-indigo-400" />
                                                    <h3 className="font-semibold text-sm">Hardware</h3>
                                                </div>
                                                {agent.hardware_class && (
                                                    <div className="flex justify-between items-center text-sm py-1 border-b border-border/50">
                                                        <span className="text-muted-foreground">Class</span>
                                                        <span className="font-medium font-mono text-xs">
                                                            {formatRegistryEnumLabel(agent.hardware_class)}
                                                        </span>
                                                    </div>
                                                )}
                                                {Array.isArray(agent.hardware_io) && agent.hardware_io.length > 0 && (
                                                    <div className="space-y-2">
                                                        <span className="text-xs text-muted-foreground uppercase tracking-wide">
                                                            I/O interfaces
                                                        </span>
                                                        <div className="flex flex-wrap gap-2">
                                                            {agent.hardware_io.map((io) => (
                                                                <Badge key={io} variant="secondary" className="text-xs">
                                                                    {formatRegistryEnumLabel(io)}
                                                                </Badge>
                                                            ))}
                                                        </div>
                                                    </div>
                                                )}
                                            </div>
                                        )}
                                        {hasInferenceProfile && (
                                            <div className="p-4 border rounded-lg bg-card/50 space-y-3">
                                                <div className="flex items-center gap-2">
                                                    <Zap className="h-4 w-4 text-indigo-400" />
                                                    <h3 className="font-semibold text-sm">Inference</h3>
                                                </div>
                                                <div className="flex flex-wrap gap-2">
                                                    {agent.inference_modes?.map((mode) => (
                                                        <Badge key={mode} variant="outline" className="text-xs font-mono">
                                                            {formatRegistryEnumLabel(mode)}
                                                        </Badge>
                                                    ))}
                                                </div>
                                            </div>
                                        )}
                                    </div>
                                </>
                            )}

                            <Separator />

                            <div className="space-y-4 pt-2">
                                <h3 className="font-semibold text-sm">Registered Skills</h3>
                                {Array.isArray(agent.capabilities?.skills) && agent.capabilities.skills.length > 0 ? (
                                    <div className="space-y-4">
                                        {agent.capabilities.skills.map((skill: { id: string, description: string }) => (
                                            <div key={skill.id} className="p-4 border rounded-lg bg-card/50">
                                                <div className="flex justify-between items-start mb-2">
                                                    <h4 className="font-semibold text-sm font-mono text-indigo-400">{skill.id}</h4>
                                                </div>
                                                <p className="text-sm text-muted-foreground">{skill.description}</p>
                                            </div>
                                        ))}
                                    </div>
                                ) : (
                                    <p className="text-sm text-muted-foreground italic">No specific skills listed.</p>
                                )}
                            </div>
                        </CardContent>
                    </Card>
                </div>

                <div className="space-y-6">
                    <Card>
                        <CardHeader>
                            <CardTitle>Service Level</CardTitle>
                        </CardHeader>
                        <CardContent className="space-y-4">
                            {agent.sla ? (
                                <div className="space-y-3 text-sm">
                                    <div className="flex justify-between items-center py-1 border-b border-border/50">
                                        <span className="text-muted-foreground">Availability</span>
                                        <span className="font-medium">{agent.sla.availability || 'N/A'}</span>
                                    </div>
                                    <div className="flex justify-between items-center py-1 border-b border-border/50">
                                        <span className="text-muted-foreground">Latency (p95)</span>
                                        <span className="font-medium">{agent.sla.max_latency_p95_ms ? `${agent.sla.max_latency_p95_ms}ms` : 'N/A'}</span>
                                    </div>
                                    <div className="flex justify-between items-center py-1 border-b border-border/50">
                                        <span className="text-muted-foreground">Error Rate</span>
                                        <span className="font-medium">{agent.sla.max_error_rate || 'N/A'}</span>
                                    </div>
                                    <div className="flex justify-between items-center py-1">
                                        <span className="text-muted-foreground">Support</span>
                                        <span className="font-medium">{agent.sla.support_hours || 'N/A'}</span>
                                    </div>
                                </div>
                            ) : (
                                <div className="text-center py-4 text-sm text-muted-foreground">
                                    <p>This agent has no published SLA.</p>
                                    <p className="mt-1">Performance is not guaranteed.</p>
                                </div>
                            )}
                        </CardContent>
                    </Card>

                    <Card>
                        <CardHeader>
                            <CardTitle>Authentication</CardTitle>
                        </CardHeader>
                        <CardContent>
                            {agent.auth?.schemes && agent.auth.schemes.length > 0 ? (
                                <div className="space-y-4">
                                    <div className="flex flex-wrap gap-2">
                                        {agent.auth.schemes.map(s => (
                                            <Badge key={s} variant="secondary">{s}</Badge>
                                        ))}
                                    </div>
                                    {agent.auth.oauth2 && (
                                        <div className="text-xs text-muted-foreground mt-4 space-y-1">
                                            <p>OAuth2 Setup available.</p>
                                            <p className="flex items-center gap-1 group">
                                                <ExternalLink className="w-3 h-3 group-hover:text-indigo-400" />
                                                <a
                                                    href={safeAuthHref(agent.auth.oauth2?.authorization_url)}
                                                    target="_blank"
                                                    rel="noreferrer"
                                                    className="group-hover:text-indigo-400 underline decoration-border underline-offset-2"
                                                >
                                                    Auth URL
                                                </a>
                                            </p>
                                        </div>
                                    )}
                                </div>
                            ) : (
                                <p className="text-sm text-muted-foreground">No authentication required.</p>
                            )}
                        </CardContent>
                    </Card>

                </div>
            </div>
        </div>
    );
}
