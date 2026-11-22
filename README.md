# Andrew Baeten — Senior WordPress & WooCommerce Developer

**WordPress · WooCommerce · Custom PHP · Elementor & Gutenberg · UX/UI · Website QA**

I design and build responsive WordPress websites and WooCommerce stores for businesses, agencies and in-house teams. I also develop custom PHP plugins, API integrations and repeatable quality checks so websites are easier to maintain and safer to release.

**10+ years in WordPress · 90+ delivered projects · 120+ websites and webshops under management**

Based in the Netherlands · WordPress Developer at **Webactueel** · Open to **fully remote WordPress roles** and selected freelance/contract projects.

**[View real website case studies](https://andrewbaeten.nl/category/cases/)** · **[GitHub portfolio](#selected-engineering-work)** · **[Email me](mailto:info@andrewbaeten.nl)** · [LinkedIn](https://www.linkedin.com/in/andrew-baeten-305a1478/)

## Start here

- **Hiring for a fully remote WordPress/WooCommerce role?** Review the [six selected engineering projects](#selected-engineering-work), their source code, tests and documented limits.
- **Planning a website or webshop?** Explore [real client case studies](https://andrewbaeten.nl/category/cases/) covering the problem, my role and the solution.
- **Want to collaborate?** [Email me](mailto:info@andrewbaeten.nl) or connect on [LinkedIn](https://www.linkedin.com/in/andrew-baeten-305a1478/).

## Website & design cases

Real websites are the fastest way to evaluate my design, responsive layout and client-facing work. Each link opens a case study describing the challenge, my role and the solution. The screenshots are from my public portfolio.

| WordPress design | WooCommerce | Non-profit UX |
| :---: | :---: | :---: |
| [![Spring Architecten website desktop presentation](https://andrewbaeten.nl/wp-content/uploads/2026/05/spring-architecten-homepage-macbook-mockup.png)](https://andrewbaeten.nl/spring-architecten/) | [![RBMB WooCommerce webshop desktop screenshot](https://andrewbaeten.nl/wp-content/uploads/2026/04/rbmb-desktop-homepage-1.png)](https://andrewbaeten.nl/rbmb/) | [![Wehear4u WordPress website desktop screenshot](https://andrewbaeten.nl/wp-content/uploads/2026/04/wehear4u-desktop-homepage-1.png)](https://andrewbaeten.nl/wehear4u/) |
| **[Spring Architecten](https://andrewbaeten.nl/spring-architecten/)** — project-led architecture portfolio | **[RBMB](https://andrewbaeten.nl/rbmb/)** — product discovery and purchasing journeys | **[Wehear4u](https://andrewbaeten.nl/wehear4u/)** — clear donation and participation routes |

More examples: **[Website, webshop and plugin case studies](https://andrewbaeten.nl/category/cases/)**, including mobile layouts and project explanations.

*These are portfolio case studies, not proof of conversion increases or performance metrics. Individual cases identify my role and any Webactueel collaboration; code repositories below are separate inspectable engineering examples.*

**Related code-based design examples (not the client websites shown above):** [Gutenberg block theme](https://github.com/Yolol100/theme/tree/main/theme/webactueel-starter) · [Browser and visual QA](https://github.com/Yolol100/Designchecker/tree/main/src) · [WordPress content editor](https://github.com/Yolol100/ACF-Text-Manager#workflow-at-a-glance).

## What I bring to a project

- **Websites people can use:** responsive WordPress builds, clear information structure, accessible interfaces and maintainable content editing.
- **WooCommerce and custom PHP:** product and order workflows, APIs, webhooks, ACF, Gutenberg, Elementor and custom plugins.
- **Safer releases:** reproducible tests, GitHub Actions, Playwright, accessibility checks, performance diagnostics and rollback-aware changes.

## Selected engineering work

Prefer code over screenshots? These six code projects show my approach to WordPress development, integrations, frontend architecture and quality assurance. Their implementation and test links are evidence of the engineering work, not claims of measured client revenue or performance gains.

| Project | Who it helps / problem solved | Review the implementation |
| --- | --- | --- |
| [ACF Page Text Manager](https://github.com/Yolol100/ACF-Text-Manager) | For WordPress editors and agencies: review page, ACF and SEO content in one place; validate bulk CSV/XLSX changes before applying them. | [Admin workflow and validation](https://github.com/Yolol100/ACF-Text-Manager#verification) · [UI screenshots](https://andrewbaeten.nl/acf-page-text-manager/) |
| [SooCool for WooCommerce](https://github.com/Yolol100/soocool-for-woocommerce) | For WooCommerce store teams: send eligible orders to a transport provider; handle status updates, retries and labels with safeguards. | [Webhook and runtime tests](https://github.com/Yolol100/soocool-for-woocommerce#technical-review) · [Order-flow screenshots](https://andrewbaeten.nl/socool-for-woocommerce/) |
| [Content Sync Manager](https://github.com/Yolol100/Content-Sync-Manager) | For website teams: export or update structured WordPress content and media with review, validation and recovery paths. | [Tests and release checks](https://github.com/Yolol100/Content-Sync-Manager#quick-technical-review) · [Editor screenshots](https://andrewbaeten.nl/content-sync-manager/) |
| [WordPress Block Theme Starter](https://github.com/Yolol100/theme) | For agency developers: start new sites with native Gutenberg templates without making a page builder a core dependency. | [Architecture and QA](https://github.com/Yolol100/theme#what-to-review) |
| [Designchecker](https://github.com/Yolol100/Designchecker) | For QA and website teams: collect reproducible browser, visual, accessibility and performance checks before a release. | [TypeScript, Playwright and tests](https://github.com/Yolol100/Designchecker#quick-code-review-route) |
| [UltraCache Pro](https://github.com/Yolol100/Ultracache-pro) | For WordPress and WooCommerce teams: optimize caching and delivery while protecting checkout, account and other dynamic flows. | [Compatibility and runtime checks](https://github.com/Yolol100/Ultracache-pro#verification) |


### Concrete recent improvements

These merged pull requests show specific code or test improvements in the selected projects—not client revenue, production deployment or full-site certifications.

- **ACF Page Text Manager:** a [guard against stale import previews](https://github.com/Yolol100/ACF-Text-Manager/pull/10) now checks for newer ACF edits before applying an older import plan, reducing the risk of overwriting an editor's later changes.
- **SooCool for WooCommerce:** [mixed-weight box-capacity regression testing](https://github.com/Yolol100/soocool-for-woocommerce/pull/20) extends isolated compatibility evidence; it does not test actual deliveries or change production plugin code.
- **Content Sync Manager:** [safer WordPress AJAX handling](https://github.com/Yolol100/Content-Sync-Manager/pull/24) stops removing unrelated third-party callbacks; staging compatibility still needs separate validation.
- **WordPress Block Theme Starter:** [raw ZIP filename validation](https://github.com/Yolol100/theme/pull/7) covers a Windows path-safety edge case; this is not a client-site deployment.
- **Designchecker:** [fail-closed anti-bot detection](https://github.com/Yolol100/Designchecker/pull/110) prevents a challenge page from being reported as a successful website observation.
- **UltraCache Pro:** [stricter early-cache Cookie header validation](https://github.com/Yolol100/Ultracache-pro/pull/18) addresses malformed-header parsing differences; no real-world performance increase is claimed.

## More projects by area

More specialist work: [Technical SEO checks](https://github.com/Yolol100/seochecker) · [WordPress Connector](https://github.com/Yolol100/wordpressconnector) · [Additional public repositories](https://github.com/Yolol100?tab=repositories)

## How I work

**Understand the audience and problem → design a maintainable solution → implement → run automated and human checks → document and hand over.**

My focus is both visual and technical: accessible layouts, reliable integrations, sensible content management and clear communication. Automated checks support release decisions but do not replace real-device, client or production verification.

**Recent merged source-level changes (November 2026):** [Read-only responsive UX/CTA checks](https://github.com/Yolol100/Designchecker/pull/111) · [Playwright contract and patched dependencies](https://github.com/Yolol100/elementorjson/pull/86) · [Immutable Java CI action pin](https://github.com/Yolol100/seochecker/pull/61) · [Playwright rollback-runner compatibility](https://github.com/Yolol100/Checklist/pull/43). These are merged pull requests, not proof of production performance, client outcomes or complete feature testing.

## Background & contact

Available for relevant **fully remote WordPress/WooCommerce roles** and selected freelance or contract collaborations.

**[See client work](https://andrewbaeten.nl/)** · **[Get in touch](mailto:info@andrewbaeten.nl)** · [LinkedIn](https://www.linkedin.com/in/andrew-baeten-305a1478/)
