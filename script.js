(() => {
  if (!window.gsap || !window.ScrollTrigger) return;

  const { gsap, ScrollTrigger } = window;
  gsap.registerPlugin(ScrollTrigger);

  const media = gsap.matchMedia();

  media.add(
    {
      desktop: "(min-width: 768px)",
      mobile: "(max-width: 767px)",
      reduceMotion: "(prefers-reduced-motion: reduce)",
    },
    (context) => {
      const { desktop, reduceMotion } = context.conditions;
      const motionTargets = [
        ".nav",
        ".hero h1",
        ".hero p",
        ".hero .button",
        ".hero__artwork",
        ".hero__mark",
        ".agent-row img",
        ".process__mark",
        ".process-stage__image img",
        ".promise__mark",
      ];

      if (reduceMotion) {
        gsap.set(motionTargets, { clearProps: "all" });
        return undefined;
      }

      const intro = gsap.timeline({ defaults: { ease: "power3.out" } });

      intro
        .from(".nav", { y: -12, duration: 0.65 })
        .from(".hero h1", { y: 26, duration: 0.82 }, "-=0.35")
        .from(".hero p", { y: 18, duration: 0.68 }, "-=0.48")
        .from(".hero .button", { y: 10, duration: 0.52 }, "-=0.38")
        .from(".hero__artwork", { x: desktop ? 32 : 12, duration: 1.05 }, 0.08)
        .from(".hero__mark", { rotation: -8, duration: 1.15 }, 0.12);

      gsap.to(".hero__artwork", {
        yPercent: 4,
        ease: "none",
        scrollTrigger: {
          trigger: ".hero",
          start: "top top",
          end: "bottom top",
          scrub: 1,
        },
      });

      gsap.to(".hero__mark", {
        yPercent: -7,
        rotation: 4,
        ease: "none",
        scrollTrigger: {
          trigger: ".hero",
          start: "top top",
          end: "bottom top",
          scrub: 1,
        },
      });

      gsap.to(".agent-row img", {
        y: (index) => (index % 2 === 0 ? -5 : 5),
        stagger: 0.04,
        ease: "none",
        scrollTrigger: {
          trigger: ".compatibility",
          start: "top bottom",
          end: "bottom top",
          scrub: 1,
        },
      });

      const processMotion = gsap.timeline({
        defaults: { ease: "none" },
        scrollTrigger: {
          trigger: ".process",
          start: "clamp(top bottom)",
          end: "clamp(bottom top)",
          scrub: 1,
        },
      });

      processMotion
        .to(".process__mark", { x: desktop ? 48 : 12, rotation: 7 }, 0)
        .to(".process-stage--raw .process-stage__image img", { y: -18, rotation: 0.6 }, 0)
        .to(".process-stage--refined .process-stage__image img", { y: -32 }, 0)
        .to(".process-stage--kept .process-stage__image img", { y: -20, rotation: -0.6 }, 0);

      gsap.to(".promise__mark", {
        y: desktop ? -34 : -18,
        rotation: -5,
        ease: "none",
        scrollTrigger: {
          trigger: ".promise",
          start: "clamp(top bottom)",
          end: "clamp(bottom top)",
          scrub: 1,
        },
      });

      return undefined;
    },
  );

  const refresh = () => ScrollTrigger.refresh();
  window.addEventListener("load", refresh, { once: true });
  document.fonts?.ready.then(refresh);

  window.addEventListener(
    "pagehide",
    () => {
      media.revert();
      ScrollTrigger.getAll().forEach((trigger) => trigger.kill());
    },
    { once: true },
  );
})();
