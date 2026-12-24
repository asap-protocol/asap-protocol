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
      <Badge variant={value ? 'default' : 'secondary'}>
        {label}: {value ? 'Yes' : 'No'}
      </Badge>
    );
  };

  return (
    <div className="space-y-8">
      <div>
        <Button variant="ghost" asChild className="mb-2 -ml-4">
          <Link href="/browse" className="text-muted-foreground flex items-center">
            <ArrowLeft className="mr-2 h-4 w-4" />
            Back to Registry
          </Link>
        </Button>

        <div className="flex flex-col justify-between gap-4 md:flex-row md:items-start">
          <div>
            <div className="flex items-center gap-3">
              <h1 className="text-3xl font-bold tracking-tight">{agent.name}</h1>
              {isRevoked && (
                <Badge variant="destructive" className="px-2 py-0.5 text-sm">
                  Revoked
                </Badge>
              )}
            </div>
            <p className="text-muted-foreground mt-2 max-w-2xl text-lg">{agent.description}</p>
            <div className="mt-4 flex flex-wrap items-center gap-2">
              <Badge variant="outline" className="py-1 font-mono text-xs">
                {agent.id}
              </Badge>
              {protocolVersion && (
                <Badge variant="secondary" className="font-mono text-xs">
                  ASAP {protocolVersion}
                </Badge>
              )}
              {agent.built_with && (
                <Badge variant="outline" className="text-xs">
                  {agent.built_with}
                </Badge>
              )}
              {agent.sla ? (
                <Badge
                  variant="default"
                  className="flex items-center gap-1 bg-emerald-600 hover:bg-emerald-700"
                >
                  <ShieldCheck className="h-3 w-3" />
                  Verified SLA
                </Badge>
              ) : null}
              {agent.auth?.schemes && agent.auth.schemes.length > 0 ? (
                <Badge variant="outline" className="flex items-center gap-1">
                  <ShieldAlert className="h-3 w-3" />
                  Auth Required
                </Badge>
              ) : null}
              {agentEndpoint && (
                <AgentStatusBadge
                  endpoint={agentEndpoint}
                  skipReachabilityCheck={agent.online_check === false}
                  size="default"
                />
              )}
            </div>
          </div>

          <div className="flex min-w-48 shrink-0 flex-col gap-3">
            <AgentConnectActions endpoint={agentEndpoint} />
            <div>
              <p className="text-muted-foreground mb-1.5 text-xs font-medium tracking-wide uppercase">
                Endpoint URL
              </p>
              <div className="bg-muted/50 rounded-md border p-3 font-mono text-xs break-all selection:bg-indigo-500/30">
                {agent.endpoints?.asap ?? (agent.endpoints as { http?: string })?.http}
              </div>
            </div>
            {(agent.repository_url || agent.documentation_url) && (
              <div className="flex flex-wrap gap-2">
                {agent.repository_url && (
                  <Button variant="outline" size="sm" className="text-xs" asChild>
                    <a
                      href={safeAuthHref(agent.repository_url)}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="flex items-center gap-1"
                    >
                      <ExternalLink className="h-3 w-3" /> Repository
                    </a>
                  </Button>
                )}
                {agent.documentation_url && (
                  <Button variant="outline" size="sm" className="text-xs" asChild>
                    <a
                      href={safeAuthHref(agent.documentation_url)}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="flex items-center gap-1"
                    >
                      <ExternalLink className="h-3 w-3" /> Documentation
                    </a>
                  </Button>
                )}
              </div>
            )}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 md:grid-cols-3">
        <div className="space-y-6 md:col-span-2">
          <UsageSnippets agentId={agent.id ?? ''} endpoint={agentEndpoint} />

          <Card>
            <CardHeader>
              <CardTitle>Capabilities & Skills</CardTitle>
              <CardDescription>
                Discover what this agent can do via ASAP Protocol.
                {protocolVersion ? <> Negotiates protocol version {protocolVersion}.</> : null}
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="mb-4 flex cursor-default flex-wrap gap-2">
                {renderBooleanBadge(agent.capabilities?.state_persistence, 'State Persistence')}
                {renderBooleanBadge(agent.capabilities?.streaming, 'Streaming')}
              </div>

              {(hasHardwareProfile || hasInferenceProfile) && (
                <>
                  <Separator />
                  <div className="grid gap-4 pt-2 sm:grid-cols-2">
                    {hasHardwareProfile && (
                      <div className="bg-card/50 space-y-3 rounded-lg border p-4">
                        <div className="flex items-center gap-2">
                          <Cpu className="h-4 w-4 text-indigo-400" />
                          <h3 className="text-sm font-semibold">Hardware</h3>
                        </div>
                        {agent.hardware_class && (
                          <div className="border-border/50 flex items-center justify-between border-b py-1 text-sm">
                            <span className="text-muted-foreground">Class</span>
                            <span className="font-mono text-xs font-medium">
                              {formatRegistryEnumLabel(agent.hardware_class)}
                            </span>
                          </div>
                        )}
                        {Array.isArray(agent.hardware_io) && agent.hardware_io.length > 0 && (
                          <div className="space-y-2">
                            <span className="text-muted-foreground text-xs tracking-wide uppercase">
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
                      <div className="bg-card/50 space-y-3 rounded-lg border p-4">
                        <div className="flex items-center gap-2">
                          <Zap className="h-4 w-4 text-indigo-400" />
                          <h3 className="text-sm font-semibold">Inference</h3>
                        </div>
                        <div className="flex flex-wrap gap-2">
                          {agent.inference_modes?.map((mode) => (
                            <Badge key={mode} variant="outline" className="font-mono text-xs">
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
                <h3 className="text-sm font-semibold">Registered Skills</h3>
                {Array.isArray(agent.capabilities?.skills) &&
                agent.capabilities.skills.length > 0 ? (
                  <div className="space-y-4">
                    {agent.capabilities.skills.map((skill: { id: string; description: string }) => (
                      <div key={skill.id} className="bg-card/50 rounded-lg border p-4">
                        <div className="mb-2 flex items-start justify-between">
                          <h4 className="font-mono text-sm font-semibold text-indigo-400">
                            {skill.id}
                          </h4>
                        </div>
                        <p className="text-muted-foreground text-sm">{skill.description}</p>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-muted-foreground text-sm italic">No specific skills listed.</p>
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
                  <div className="border-border/50 flex items-center justify-between border-b py-1">
                    <span className="text-muted-foreground">Availability</span>
                    <span className="font-medium">{agent.sla.availability || 'N/A'}</span>
                  </div>
                  <div className="border-border/50 flex items-center justify-between border-b py-1">
                    <span className="text-muted-foreground">Latency (p95)</span>
                    <span className="font-medium">
                      {agent.sla.max_latency_p95_ms ? `${agent.sla.max_latency_p95_ms}ms` : 'N/A'}
                    </span>
                  </div>
                  <div className="border-border/50 flex items-center justify-between border-b py-1">
                    <span className="text-muted-foreground">Error Rate</span>
                    <span className="font-medium">{agent.sla.max_error_rate || 'N/A'}</span>
                  </div>
                  <div className="flex items-center justify-between py-1">
                    <span className="text-muted-foreground">Support</span>
                    <span className="font-medium">{agent.sla.support_hours || 'N/A'}</span>
                  </div>
                </div>
              ) : (
                <div className="text-muted-foreground py-4 text-center text-sm">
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
                    {agent.auth.schemes.map((s) => (
                      <Badge key={s} variant="secondary">
                        {s}
                      </Badge>
                    ))}
                  </div>
                  {agent.auth.oauth2 && (
                    <div className="text-muted-foreground mt-4 space-y-1 text-xs">
                      <p>OAuth2 Setup available.</p>
                      <p className="group flex items-center gap-1">
                        <ExternalLink className="h-3 w-3 group-hover:text-indigo-400" />
                        <a
                          href={safeAuthHref(agent.auth.oauth2?.authorization_url)}
                          target="_blank"
                          rel="noreferrer"
                          className="decoration-border underline underline-offset-2 group-hover:text-indigo-400"
                        >
                          Auth URL
                        </a>
                      </p>
                    </div>
                  )}
                </div>
              ) : (
                <p className="text-muted-foreground text-sm">No authentication required.</p>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
