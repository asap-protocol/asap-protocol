'use client';

import Link from 'next/link';
import { Manifest } from '@/types/protocol';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import {
  Carousel,
  CarouselContent,
  CarouselItem,
  CarouselNext,
  CarouselPrevious,
} from '@/components/ui/carousel';
import { Badge } from '@/components/ui/badge';

interface FeaturedAgentsProps {
  agents: Manifest[];
}

export function FeaturedAgents({ agents }: FeaturedAgentsProps) {
  if (agents.length === 0) {
    return null; // Don't show the section if no agents yet
  }

  return (
    <section className="w-full overflow-hidden border-t border-zinc-900 bg-zinc-950 py-20 text-center lg:text-left">
      <div className="container mx-auto px-4 md:px-6">
        <div className="mb-10 flex flex-col gap-4 text-center">
          <h2 className="text-3xl font-bold tracking-tight text-white sm:text-4xl">
            What a listing looks like
          </h2>
          <p className="mx-auto max-w-[600px] text-zinc-400">
            These sample listings show how agents appear in the registry. They do not run. To run an
            agent, start from a{' '}
            <Link
              href="/#templates"
              className="text-indigo-400 underline underline-offset-4 hover:text-indigo-300"
            >
              template
            </Link>
            .
          </p>
        </div>

        <div className="mx-auto max-w-5xl px-12 md:px-16">
          {/* We add px-12 to Carousel wrapper so arrows have space without overlapping cards */}
          <Carousel
            opts={{
              align: 'start',
              loop: true,
            }}
            className="w-full"
          >
            <CarouselContent className="-ml-2 md:-ml-4">
              {agents.map((agent) => (
                <CarouselItem
                  key={agent.id}
                  className="basis-full pl-2 md:basis-1/2 md:pl-4 lg:basis-1/3"
                >
                  <div className="p-1">
                    <Card className="border-white/10 bg-zinc-950/50 shadow-[0_0_15px_rgba(0,0,0,0.5)] backdrop-blur-sm transition-all hover:border-indigo-500/30 hover:bg-zinc-900/80">
                      <CardHeader className="pb-4">
                        <div className="mb-2 flex items-start justify-between">
                          <CardTitle className="line-clamp-1 text-xl text-white">
                            {agent.name}
                          </CardTitle>
                          {/* Trust badge hidden until registry provides verification. */}
                        </div>
                        <CardDescription className="line-clamp-2 min-h-[40px] text-zinc-400">
                          {agent.description}
                        </CardDescription>
                      </CardHeader>
                      <CardContent>
                        <div className="mt-2 flex flex-wrap gap-2">
                          {agent.capabilities?.skills?.slice(0, 3).map((skill, i) => (
                            <Badge
                              key={i}
                              variant="outline"
                              className="border-zinc-700 text-xs text-zinc-300"
                            >
                              {skill.id}
                            </Badge>
                          ))}
                          {agent.capabilities?.skills && agent.capabilities.skills.length > 3 && (
                            <Badge
                              variant="outline"
                              className="border-zinc-700 text-xs text-zinc-500"
                            >
                              +{agent.capabilities.skills.length - 3}
                            </Badge>
                          )}
                        </div>
                      </CardContent>
                    </Card>
                  </div>
                </CarouselItem>
              ))}
            </CarouselContent>
            <CarouselPrevious className="-left-4 border-white/10 bg-zinc-950 text-white hover:bg-zinc-800 hover:text-white sm:-left-12" />
            <CarouselNext className="-right-4 border-white/10 bg-zinc-950 text-white hover:bg-zinc-800 hover:text-white sm:-right-12" />
          </Carousel>
        </div>
      </div>
    </section>
  );
}
