<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { gsap } from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import IconSymbol from '@/components/IconSymbol.vue'
import GlareHover from '@/components/motion/GlareHover.vue'
import ShinyText from '@/components/motion/ShinyText.vue'

gsap.registerPlugin(ScrollTrigger)

const pageRef = ref(null)
let landingContext

// The hero art is still fetched from an external CDN (see PR notes): if it
// is blocked or the demo runs offline, drop the <img> so the panel falls back
// to its dark background instead of showing broken-image chrome.
function hideBrokenImage(event) {
  event.target.remove()
}

const apartmentHero =
  'https://images.unsplash.com/photo-1545324418-cc1a3fa10c00?auto=format&fit=crop&w=1600&q=80'
const apartmentDetail =
  'https://images.unsplash.com/photo-1560518883-ce09059eeffa?auto=format&fit=crop&w=1200&q=80'

const workspaces = [
  {
    icon: 'payment',
    title: 'Maintenance',
    text: 'Pay dues, track collections, and keep treasurer summaries ready.',
  },
  {
    icon: 'security',
    title: 'Gate desk',
    text: 'Verify visitors, approve entries, and handle courier handoffs.',
  },
  {
    icon: 'complaint',
    title: 'Complaints',
    text: 'Route issues, assign work, and show residents what moved.',
  },
  {
    icon: 'assistant',
    title: 'AI reports',
    text: 'Generate reviewable finance summaries and meeting minutes from live society data.',
  },
]

const artifactCards = [
  {
    icon: 'visitorApproved',
    title: 'Visitor pass',
    line: 'OTP verified at Gate 1',
    meta: 'Resident B-1204',
  },
  {
    icon: 'receipt',
    title: 'Receipt scan',
    line: 'Water pump repair captured',
    meta: 'Flagged for treasurer review',
  },
  {
    icon: 'work',
    title: 'Work item',
    line: 'Lift maintenance in progress',
    meta: 'Vendor update due today',
  },
]

const marqueeItems = [
  'Residents',
  'Treasurer',
  'Security',
  'Committee',
  'Complaints',
  'Payments',
  'Visitors',
  'Reports',
]

onMounted(() => {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return

  landingContext = gsap.context(() => {
    gsap.from('[data-enter]', {
      y: 14,
      opacity: 0,
      duration: 0.42,
      ease: 'power3.out',
      stagger: 0.045,
    })

    gsap.fromTo(
      '.apartment-card',
      { scale: 0.94, opacity: 0.74 },
      {
        scale: 1,
        opacity: 1,
        ease: 'none',
        scrollTrigger: {
          trigger: '.compact-bento',
          start: 'top 78%',
          end: 'bottom 24%',
          scrub: true,
        },
      },
    )

    gsap.from('.artifact-card', {
      y: 24,
      opacity: 0,
      duration: 0.34,
      ease: 'power2.out',
      stagger: 0.06,
      scrollTrigger: {
        trigger: '.artifact-strip',
        start: 'top 82%',
      },
    })
  }, pageRef.value)
})

onBeforeUnmount(() => {
  landingContext?.revert()
})
</script>

<template>
  <main class="landing-page" ref="pageRef">
    <nav class="landing-nav" aria-label="Landing navigation" data-enter>
      <RouterLink class="brand-lockup" to="/">
        <span class="brand-glyph"><IconSymbol name="building" :size="21" /></span>
        <span>Habitia</span>
      </RouterLink>
      <div class="nav-links" aria-label="Page sections">
        <a href="#workspace">Workspace</a>
        <a href="#flow">Flow</a>
      </div>
      <RouterLink class="nav-login" to="/login">
        Login
        <IconSymbol name="chevron" :size="17" />
      </RouterLink>
    </nav>

    <section class="hero-section" aria-labelledby="landing-title">
      <div class="hero-copy">
        <h1 id="landing-title" data-enter>
          Society work
          <span class="inline-photo" aria-hidden="true"></span>
          finally calm.
        </h1>
        <p data-enter>
          Habitia gives residents, guards, treasurers, secretaries, and committee
          members one calm V1 workspace for payments, visitors, complaints, and reports.
        </p>
        <div class="hero-actions" data-enter>
          <RouterLink class="landing-btn landing-btn-primary" to="/login">
            Login
            <IconSymbol name="chevron" :size="18" />
          </RouterLink>
          <a class="landing-btn landing-btn-secondary" href="#workspace">
            View workspace
          </a>
        </div>
      </div>

      <div class="hero-visual" data-enter>
        <img
          :src="apartmentHero"
          alt="Apartment towers seen from a residential street"
          @error="hideBrokenImage"
          width="1600"
          height="1067"
          fetchpriority="high"
          decoding="async"
        />
        <div class="hero-panel">
          <span>
            <IconSymbol name="shield" :size="18" />
            Gate activity
          </span>
          <strong>8 visitors inside</strong>
          <small>3 OTPs awaiting verification</small>
        </div>
      </div>
    </section>

    <section class="marquee-band" aria-label="Habitia connects society roles">
      <div class="marquee-track">
        <span v-for="(item, index) in [...marqueeItems, ...marqueeItems]" :key="`${item}-${index}`">{{ item }}</span>
      </div>
    </section>

    <section id="workspace" class="content-section" aria-labelledby="workspace-title">
      <div class="section-heading" data-enter>
        <h2 id="workspace-title">
          Built like a society control room, not a brochure.
        </h2>
        <p>
          The page is shorter now: fewer empty sections, more concrete surfaces,
          and imagery only where it supports the product story.
        </p>
      </div>

      <div class="compact-bento" aria-label="Habitia workspace capabilities">
        <GlareHover
          as="article"
          class="bento-card apartment-card"
          width="100%"
          height="100%"
          background="var(--c-surface)"
          border-radius="16px"
          border-color="var(--c-border)"
          glare-color="#ffffff"
          :glare-opacity="0.38"
          :glare-size="280"
          :transition-duration="640"
          data-enter
        >
          <img
            :src="apartmentDetail"
            alt="Modern apartment building exterior"
            @error="hideBrokenImage"
            width="1200"
            height="800"
            loading="lazy"
            decoding="async"
          />
          <div>
            <ShinyText
              text="CosTan Heights demo"
              color="oklch(0.92 0.05 190)"
              shine-color="#ffffff"
              :speed="3.4"
              pause-on-hover
            />
            <h3>One society, five role-safe workspaces.</h3>
          </div>
        </GlareHover>

        <GlareHover
          v-for="item in workspaces"
          :key="item.title"
          as="article"
          class="bento-card workspace-card"
          width="100%"
          height="100%"
          background="var(--c-surface)"
          border-radius="16px"
          border-color="var(--c-border)"
          glare-color="#ffffff"
          :glare-opacity="0.45"
          :glare-size="240"
          :transition-duration="620"
          data-enter
        >
          <span class="card-icon"><IconSymbol :name="item.icon" :size="20" /></span>
          <h3>{{ item.title }}</h3>
          <p>{{ item.text }}</p>
        </GlareHover>
      </div>
    </section>

    <section id="flow" class="artifact-section" aria-labelledby="flow-title">
      <div class="flow-copy" data-enter>
        <h2 id="flow-title">Small artifacts make the V1 story clearer.</h2>
        <p>
          Instead of filler stock images, these surfaces show the kinds of objects
          reviewers will actually see inside the app.
        </p>
      </div>

      <div class="artifact-strip" aria-label="Habitia product artifacts">
        <article v-for="artifact in artifactCards" :key="artifact.title" class="artifact-card">
          <span><IconSymbol :name="artifact.icon" :size="22" /></span>
          <h3>{{ artifact.title }}</h3>
          <p>{{ artifact.line }}</p>
          <small>{{ artifact.meta }}</small>
        </article>
      </div>
    </section>

    <section class="action-section" aria-labelledby="action-title">
      <h2 id="action-title">Ready to open the current Habitia app?</h2>
      <RouterLink class="landing-btn landing-btn-primary" to="/login">
        Login to role entry
        <IconSymbol name="chevron" :size="18" />
      </RouterLink>
    </section>

    <footer class="landing-footer">
      <span>Habitia</span>
      <span>Team 054 CosTan</span>
      <RouterLink to="/login">Login</RouterLink>
    </footer>
  </main>
</template>

<style scoped>
.landing-page {
  width: 100%;
  max-width: 100%;
  min-height: 100vh;
  overflow-x: hidden;
  color: var(--c-text);
  background:
    radial-gradient(circle at 12% 12%, color-mix(in oklch, var(--c-primary), transparent 82%), transparent 24rem),
    radial-gradient(circle at 88% 32%, color-mix(in oklch, var(--c-accent), transparent 84%), transparent 20rem),
    var(--c-bg);
}

.landing-nav {
  position: sticky;
  top: 12px;
  z-index: 20;
  display: grid;
  grid-template-columns: auto 1fr auto;
  align-items: center;
  gap: 16px;
  width: min(1120px, calc(100% - 28px));
  min-height: 58px;
  margin: 12px auto 0;
  padding: 8px 10px 8px 14px;
  border-radius: var(--radius-pill);
  color: white;
  background: oklch(0.18 0.035 255 / 0.94);
}

.brand-lockup,
.nav-login,
.landing-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  min-height: 44px;
  font-weight: 800;
}

.brand-lockup {
  color: white;
}

.brand-glyph,
.card-icon,
.artifact-card span {
  display: grid;
  place-items: center;
  width: 42px;
  height: 42px;
  border-radius: var(--radius-sm);
}

.brand-glyph {
  width: 38px;
  height: 38px;
  color: var(--c-accent);
  background: rgba(255, 255, 255, 0.1);
}

.nav-links {
  display: none;
  justify-content: center;
  gap: 8px;
}

.nav-links a {
  min-height: 38px;
  padding: 10px 12px;
  border-radius: var(--radius-pill);
  color: rgba(255, 255, 255, 0.78);
  font-size: 0.88rem;
  font-weight: 700;
}

.nav-links a:hover {
  color: white;
  background: rgba(255, 255, 255, 0.1);
}

.nav-login {
  min-width: 94px;
  padding: 0 16px;
  border-radius: var(--radius-pill);
  color: var(--c-primary-dark);
  background: white;
}

.hero-section {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 28px;
  align-items: center;
  width: min(1120px, calc(100% - 32px));
  min-height: calc(100vh - 86px);
  margin: 0 auto;
  padding: 48px 0 54px;
}

.hero-copy {
  display: grid;
  gap: 20px;
}

.hero-copy h1 {
  max-width: 760px;
  margin: 0;
  color: var(--c-text);
  font-size: clamp(2.65rem, 6vw, 5.35rem);
  line-height: 0.98;
  letter-spacing: -0.025em;
}

.inline-photo {
  display: inline-block;
  width: clamp(72px, 10vw, 132px);
  height: clamp(34px, 4.8vw, 60px);
  margin: 0 0.03em;
  border: 2px solid white;
  border-radius: var(--radius-pill);
  vertical-align: middle;
  background-image: url('https://images.unsplash.com/photo-1545324418-cc1a3fa10c00?auto=format&fit=crop&w=360&q=70');
  background-size: cover;
  background-position: center;
}

.hero-copy p,
.section-heading p,
.flow-copy p {
  max-width: 68ch;
  margin: 0;
  color: var(--c-text-soft);
  font-size: 1.03rem;
  line-height: 1.65;
}

.hero-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.landing-btn {
  min-width: 150px;
  border-radius: var(--radius-sm);
  padding: 13px 18px;
  transition: transform 0.16s ease, background 0.2s ease, color 0.2s ease;
}

.landing-btn:hover {
  transform: translateY(-2px);
}

.landing-btn-primary {
  color: white;
  background: var(--c-primary);
}

.landing-btn-primary:hover {
  background: var(--c-primary-dark);
}

.landing-btn-secondary {
  color: var(--c-primary-dark);
  background: white;
}

.hero-visual {
  position: relative;
  overflow: hidden;
  min-height: 360px;
  border-radius: var(--radius-lg);
  background: oklch(0.19 0.035 255);
  isolation: isolate;
}

.hero-visual img {
  width: 100%;
  height: 100%;
  min-height: 360px;
  object-fit: cover;
  filter: contrast(1.08) saturate(0.86);
}

.hero-visual::after {
  content: '';
  position: absolute;
  inset: 0;
  z-index: 1;
  background: linear-gradient(180deg, transparent 42%, rgba(5, 24, 29, 0.72));
}

.hero-panel {
  position: absolute;
  right: 18px;
  bottom: 18px;
  z-index: 2;
  display: grid;
  gap: 5px;
  width: min(270px, calc(100% - 36px));
  padding: 14px;
  border-radius: var(--radius);
  color: white;
  background: rgba(8, 31, 36, 0.86);
}

.hero-panel span {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  color: oklch(0.9 0.06 78);
  font-weight: 800;
}

.hero-panel strong {
  font-size: 1.15rem;
}

.hero-panel small {
  color: rgba(255, 255, 255, 0.74);
}

.marquee-band {
  overflow: hidden;
  padding: 18px 0;
  background: oklch(0.18 0.035 255);
  color: rgba(255, 255, 255, 0.78);
}

.marquee-track {
  display: flex;
  width: max-content;
  gap: 32px;
  animation: marquee 30s linear infinite;
}

.marquee-track span {
  font-size: clamp(0.94rem, 1.8vw, 1.35rem);
  font-weight: 800;
  white-space: nowrap;
}

.content-section,
.artifact-section {
  width: min(1120px, calc(100% - 32px));
  margin: 0 auto;
  padding: 56px 0;
}

.section-heading,
.flow-copy {
  display: grid;
  gap: 12px;
  margin-bottom: 24px;
}

.section-heading h2,
.flow-copy h2,
.action-section h2 {
  max-width: 850px;
  margin: 0;
  color: var(--c-text);
  font-size: clamp(1.9rem, 4vw, 3.7rem);
  line-height: 1.04;
  letter-spacing: -0.02em;
}

.compact-bento {
  display: grid;
  grid-auto-flow: dense;
  grid-template-columns: 1fr;
  gap: 12px;
}

.bento-card {
  position: relative;
  overflow: hidden;
  display: grid;
  align-content: end;
  min-height: 188px;
  padding: 18px;
  border: 1px solid var(--c-border);
  border-radius: var(--radius-lg);
  background: var(--c-surface);
}

.apartment-card {
  min-height: 360px;
  background: oklch(0.19 0.035 255);
  color: white;
}

.apartment-card img {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  filter: contrast(1.12) saturate(0.82);
  transition: transform 0.7s ease;
}

.apartment-card::after {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, transparent 32%, rgba(5, 24, 29, 0.82));
}

.apartment-card:hover img {
  transform: scale(1.05);
}

.apartment-card > div,
.workspace-card > * {
  position: relative;
  z-index: 1;
}

.bento-card h3 {
  margin: 12px 0 0;
  font-size: clamp(1.18rem, 2vw, 1.8rem);
  line-height: 1.12;
}

.bento-card p {
  margin: 8px 0 0;
  color: var(--c-text-soft);
  line-height: 1.55;
}

.apartment-card p,
.apartment-card h3 {
  color: white;
}

.card-icon,
.artifact-card span {
  color: var(--c-primary);
  background: var(--c-primary-soft);
}

.artifact-section {
  display: grid;
  grid-template-columns: 1fr;
  gap: 20px;
  padding-top: 32px;
}

.artifact-strip {
  display: grid;
  grid-template-columns: 1fr;
  gap: 12px;
}

.artifact-card {
  display: grid;
  gap: 10px;
  min-height: 190px;
  padding: 18px;
  border-radius: var(--radius-lg);
  color: white;
  background:
    radial-gradient(circle at 85% 10%, rgba(255, 255, 255, 0.14), transparent 9rem),
    oklch(0.22 0.055 202);
}

.artifact-card h3 {
  margin: 0;
  font-size: 1.25rem;
}

.artifact-card p {
  margin: 0;
  color: rgba(255, 255, 255, 0.88);
}

.artifact-card small {
  color: rgba(255, 255, 255, 0.66);
}

.artifact-card span {
  color: white;
  background: rgba(255, 255, 255, 0.12);
}

.action-section {
  display: grid;
  justify-items: center;
  gap: 22px;
  width: min(1120px, calc(100% - 32px));
  margin: 18px auto 36px;
  padding: 54px 22px;
  border-radius: var(--radius-lg);
  text-align: center;
  color: white;
  background:
    radial-gradient(circle at 18% 20%, rgba(255, 255, 255, 0.12), transparent 16rem),
    linear-gradient(135deg, oklch(0.24 0.055 202), oklch(0.18 0.035 255));
}

.action-section h2 {
  color: white;
}

.landing-footer {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 16px;
  padding: 0 16px 34px;
  color: var(--c-text-soft);
  font-weight: 700;
}

.landing-footer a {
  color: var(--c-primary);
}

@keyframes marquee {
  from { transform: translateX(0); }
  to { transform: translateX(-50%); }
}

@media (min-width: 720px) {
  .nav-links {
    display: flex;
  }

  .hero-section {
    grid-template-columns: 0.95fr 1.05fr;
    padding-top: 34px;
  }

  .compact-bento {
    grid-template-columns: repeat(4, minmax(0, 1fr));
    grid-auto-rows: 190px;
  }

  .apartment-card {
    grid-column: span 2;
    grid-row: span 2;
    min-height: 0;
  }

  .workspace-card {
    min-height: 0;
  }

  .artifact-section {
    grid-template-columns: 0.78fr 1.22fr;
    align-items: start;
  }

  .artifact-strip {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

@media (max-width: 520px) {
  .landing-nav {
    grid-template-columns: 1fr auto;
  }

  .brand-lockup span:last-child {
    display: none;
  }

  .hero-copy h1 {
    font-size: clamp(2.55rem, 13vw, 3.8rem);
  }

  .hero-actions,
  .landing-btn {
    width: 100%;
  }

  .hero-visual {
    min-height: 300px;
  }

  .hero-visual img {
    min-height: 300px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .marquee-track {
    animation: none;
  }

  .landing-btn:hover,
  .apartment-card:hover img {
    transform: none;
  }
}
</style>
