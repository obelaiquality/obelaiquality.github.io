// User site for the obelaiquality account: served at the domain root.
// Project sites (for example /concept-forge/) live under the same domain, so no page here may use a repo name as its path.
import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

export default defineConfig({
  site: 'https://obelaiquality.github.io',
  trailingSlash: 'always',
  integrations: [sitemap()],
});
