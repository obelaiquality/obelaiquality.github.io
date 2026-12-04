// Resolve a project image by project id and file name. Raster files go through astro:assets;
// SVG diagrams are served as plain URLs so their text stays sharp.
const raster = import.meta.glob('../assets/work/*/*.{png,jpg}', { eager: true, import: 'default' });
const vector = import.meta.glob('../assets/work/*/*.svg', { eager: true, query: '?url', import: 'default' });

export function img(id, file) {
  const key = `../assets/work/${id}/${file}`;
  if (file.endsWith('.svg')) {
    if (!vector[key]) throw new Error(`missing image ${key}`);
    return { svg: true, src: vector[key] };
  }
  if (!raster[key]) throw new Error(`missing image ${key}`);
  return { svg: false, meta: raster[key] };
}
