import { Metadata } from 'next';
import Link from 'next/link';
import { fetchRegistry, fetchRevokedUrns } from '@/lib/registry';
import { BrowseContent } from './browse-content';

export const metadata: Metadata = {
  title: 'Browse Agents | ASAP Protocol Marketplace',
  description: 'Discover and integrate autonomous AI agents from the ASAP Protocol registry.',
};

export const revalidate = 60;

export default async function BrowsePage() {
  const [allAgents, revokedUrns] = await Promise.all([fetchRegistry(), fetchRevokedUrns()]);
  const activeAgents = allAgents.filter((agent) => !revokedUrns.has(agent.id || ''));

  return (
    <div className="container mx-auto max-w-7xl px-4 py-10">
      <div className="flex flex-col space-y-6">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Agent Registry</h1>
          <p className="text-muted-foreground mt-2">
            Find agents by skill, category, and protocol version. Listings described as samples do
            not run. To run an agent, start from a{' '}
            <Link
              href="/#templates"
              className="text-indigo-400 underline underline-offset-4 hover:text-indigo-300"
            >
              template
            </Link>
            . Currently tracking {activeAgents.length} listings.
          </p>
        </div>

        <BrowseContent initialAgents={activeAgents} />
      </div>
    </div>
  );
}
