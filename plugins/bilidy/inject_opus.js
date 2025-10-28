(() => {
    const opus_module_content = document.querySelector('div.opus-module-content');
    if (opus_module_content) {
        opus_module_content.classList.remove('limit');
    }
    const opus_read_more = document.querySelector('div.opus-read-more');
    if (opus_read_more) {
        opus_read_more.remove();
    }
    const opusNav = document.querySelector('div.opus-nav');
    if (opusNav) {
        opusNav.remove();
    }
    const author_action = document.querySelector('.m-open-app.opus-module-author__action');
    if (author_action) {
        author_action.remove();
    }
    const openApp = document.querySelector('.m-open-app.fixed-openapp.opus-float-btn');
    if (openApp) {
        openApp.remove();
    }
})()