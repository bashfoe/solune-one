import '@fontsource-variable/bricolage-grotesque/wdth.css';
import './style.css';

// the 404 is served at any depth: the way back goes to the site root, not to "./" of the missing path
document.querySelector<HTMLAnchorElement>('.link')!.href = import.meta.env.BASE_URL;
