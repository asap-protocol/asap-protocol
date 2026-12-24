import { existsSync } from 'node:fs';
import { resolve } from 'node:path';

import { render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';

import { DistLoopPrimaryCtas } from '@/components/landing/DistLoopPrimaryCtas';
import { FeaturesSection } from '@/components/landing/FeaturesSection';
import { HeroSection } from '@/components/landing/HeroSection';
import { TemplatesSection } from '@/components/landing/TemplatesSection';
import { WhatsNewRibbon } from '@/components/landing/WhatsNewRibbon';
import {
  BUILD_FOR_AGENTS_GUIDE_URL,
  CURRENT_RELEASE_TAGLINE,
  CURRENT_RELEASE_VERSION,
  STARTERS_URL,
  interopReleaseLinks,
} from '@/lib/landing/dist-loop-links';
import { TEMPLATE_CTA_IDS } from '@/lib/telemetry/homepage-cta-ids';

vi.mock('@/components/ui/background-paths', () => ({
  BackgroundPaths: () => null,
}));

function linkByCta(container: HTMLElement, cta: string): HTMLElement {
  const link = container.querySelector(`[data-cta="${cta}"]`);
  if (!(link instanceof HTMLElement)) {
    throw new Error(`Expected link with data-cta="${cta}"`);
  }
  return link;
}

describe('Dist Loop landing link contract', () => {
  it('wires DistLoopPrimaryCtas to guide/starters with safe external attrs', () => {
    render(
      <DistLoopPrimaryCtas
        buildForAgentsCtaId="hero-build-for-agents"
        viewStartersCtaId="hero-view-starters"
      />
    );

    const guide = screen.getByRole('link', { name: /build for agents/i });
    expect(guide).toHaveAttribute('href', BUILD_FOR_AGENTS_GUIDE_URL);
    expect(guide).toHaveAttribute('data-cta', 'hero-build-for-agents');
    expect(guide).toHaveAttribute('target', '_blank');
    expect(guide).toHaveAttribute('rel', 'noopener noreferrer');

    const starters = screen.getByRole('link', { name: /view starters/i });
    expect(starters).toHaveAttribute('href', STARTERS_URL);
    expect(starters).toHaveAttribute('data-cta', 'hero-view-starters');
    expect(starters).toHaveAttribute('target', '_blank');
    expect(starters).toHaveAttribute('rel', 'noopener noreferrer');
  });

  it('points the hero badge at the v2.6.2 Interop announcement', () => {
    render(<HeroSection />);

    const badge = screen.getByRole('link', {
      name: /read the v2\.6\.2 interop announcement/i,
    });
    expect(badge).toHaveAttribute('href', '#interop');
    expect(badge).toHaveAttribute('data-cta', 'hero-release-262');
    expect(badge).toHaveTextContent(`v${CURRENT_RELEASE_VERSION} ${CURRENT_RELEASE_TAGLINE}`);
  });

  it('keeps the four hero destinations with a quieter marketplace pair', () => {
    render(<HeroSection />);

    expect(screen.getByRole('link', { name: /build for agents/i })).toHaveAttribute(
      'data-cta',
      'hero-build-for-agents'
    );
    expect(screen.getByRole('link', { name: /view starters/i })).toHaveAttribute(
      'data-cta',
      'hero-view-starters'
    );
    expect(screen.getByRole('link', { name: 'Explore Agents' })).toHaveAttribute('href', '/browse');
    expect(screen.getByRole('link', { name: 'Register Agent' })).toHaveAttribute(
      'href',
      '/dashboard/register'
    );
  });

  it('links the Interop announcement to the guide, migration, changelog, and extension', () => {
    render(<WhatsNewRibbon />);

    const ribbon = screen.getByRole('complementary', {
      name: 'v2.6.2 Interop',
    });

    expect(ribbon).toHaveAttribute('id', 'interop');
    expect(ribbon).toHaveTextContent('Verify signed A2A v1.0 Agent Cards');
    expect(ribbon).toHaveTextContent('MCP authorization (OAuth 2.1)');
    expect(ribbon).toHaveTextContent('Run compliance checks for both flows');
    const links = interopReleaseLinks();
    for (const [cta, href] of [
      ['docs-interop-260', links.guide],
      ['docs-migration-262', links.migration],
      ['release-changelog-262', links.changelog],
    ] as const) {
      const link = linkByCta(ribbon, cta);
      expect(link).toHaveAttribute('href', href);
      expect(link).toHaveAttribute('target', '_blank');
      expect(link).toHaveAttribute('rel', 'noopener noreferrer');
    }
    expect(linkByCta(ribbon, 'docs-a2a-extension-260')).toHaveAttribute(
      'href',
      '/a2a/extensions/manifest/v1'
    );
    expect(linkByCta(ribbon, 'docs-build-for-agents')).toHaveAttribute(
      'href',
      BUILD_FOR_AGENTS_GUIDE_URL
    );
    expect(linkByCta(ribbon, 'docs-starters')).toHaveAttribute('href', STARTERS_URL);
  });

  it('links each template to repository code and shows a command that has a script', () => {
    const { container } = render(<TemplatesSection />);
    const inRepository = (path: string) => existsSync(resolve(process.cwd(), '../..', path));

    const links = screen.getAllByRole('link');
    expect(links).toHaveLength(Object.keys(TEMPLATE_CTA_IDS).length);
    for (const link of links) {
      const [, repoPath] =
        link
          .getAttribute('href')
          ?.match(
            /^https:\/\/github\.com\/asap-protocol\/asap-protocol\/(?:blob|tree)\/main\/(.+)$/
          ) ?? [];
      expect(repoPath).toBeDefined();
      expect(inRepository(repoPath), repoPath).toBe(true);
    }

    const commands = [...container.querySelectorAll('li code')].map((code) => code.textContent);
    expect(commands).toHaveLength(7);
    for (const command of commands) {
      const [, script, module] = command?.match(/ python (?:(\S+\.py)|-m (\S+))$/) ?? [];
      const path = script ?? `${module.replace(/^asap\./, 'src.asap.').replaceAll('.', '/')}.py`;
      expect(inRepository(path), path).toBe(true);
    }
  });

  it('routes FeaturesSection cards to external GitHub docs, not /features/*', () => {
    render(<FeaturesSection />);

    const featureLinks = screen
      .getAllByRole('link')
      .filter((link) => link.getAttribute('data-cta')?.startsWith('feature-'));

    expect(featureLinks.length).toBeGreaterThan(0);
    for (const link of featureLinks) {
      const href = link.getAttribute('href') ?? '';
      expect(href).toMatch(/^https:\/\/github\.com\/asap-protocol\/asap-protocol\/blob\/main\//);
      expect(href).not.toMatch(/^\/features\//);
      expect(link).toHaveAttribute('target', '_blank');
      expect(link).toHaveAttribute('rel', 'noopener noreferrer');
    }
  });
});
