<div align="center">
<img src="docs/banner.svg" alt="SonicScape Media" width="100%">

<a href="https://jonnyrnr.github.io/sonicScapeMedia/"><img alt="demo live" src="https://img.shields.io/badge/demo-live-7c5cff?style=for-the-badge&logo=githubpages&logoColor=fff"></a>
<a href="https://github.com/jonnyrnr/sonicScapeMedia/actions"><img alt="deploy" src="https://img.shields.io/github/actions/workflow/status/jonnyrnr/sonicScapeMedia/pages.yml?style=for-the-badge&label=build"></a>
<a href="LICENSE"><img alt="license MIT" src="https://img.shields.io/badge/license-MIT-22c55e?style=for-the-badge"></a>

<img alt="HTML5" src="https://img.shields.io/badge/HTML5-E34F26?style=flat-square&logo=html5&logoColor=fff">
<img alt="CSS3" src="https://img.shields.io/badge/CSS3-663399?style=flat-square&logo=css&logoColor=fff">
<img alt="JavaScript" src="https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=000">

### The website for Jonny Wiese's freelance AV, IT and music-tech business in Phoenix, AZ.

**[▶ Open the live app](https://jonnyrnr.github.io/sonicScapeMedia/)** · the site itself

</div>

<p align="center"><img src="docs/demo.gif" alt="SonicScape Media demo" width="820"></p>

## ✨ Features

- Dark, fast single page: hero, services, selected work, contact
- Animated canvas waveform background (respects `prefers-reduced-motion`)
- Project cards linking straight to live demos
- Zero dependencies, no build step; deploys to GitHub Pages on every push

## 🧠 How it works

Plain `index.html` + `style.css` + `script.js`. The background is a `<canvas>` drawing layered sine waves with a violet→cyan gradient; everything else is semantic HTML and CSS grid.

## 🚀 Run it

```bash
git clone https://github.com/jonnyrnr/sonicScapeMedia.git && cd sonicScapeMedia
python3 -m http.server 8080   # or just open index.html
```

## 🗺️ Roadmap

- [ ] Photo gallery of AV jobs
- [ ] Contact form (Formspree) alongside email
- [ ] Custom domain

## 📄 License

MIT © Jonathan Wiese ([@jonnyrnr](https://github.com/jonnyrnr)). See [LICENSE](LICENSE).
