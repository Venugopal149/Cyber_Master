/* One shared photo per brand area, including pages in nested folders. */
(() => {
    const init = () => {
        const logoSrc = '/assets/images/cyber-master-logo.jpg';
        if (!document.getElementById('shared-brand-styles')) {
            const styles = document.createElement('style');
            styles.id = 'shared-brand-styles';
            styles.textContent = `
                .shared-brand-logo { display:inline-block; width:40px; height:40px;
                    flex:0 0 40px; object-fit:cover; vertical-align:middle;
                    border-radius:50%; border:1px solid rgba(0,234,255,.72);
                    box-shadow:0 0 14px rgba(0,234,255,.3); }
                .shared-brand-row { display:flex; align-items:center; gap:10px; }
                .shared-brand-slot { display:inline-flex; align-items:center;
                    justify-content:center; flex:0 0 40px; width:40px; height:40px;
                    padding:0; transform:none; background:none; border:0; box-shadow:none; }
            `;
            document.head.append(styles);
        }
        const selector = '.logo-area, .logo, .footer-logo, .brand, .brand-title, .brand-name, .brand-icon, .logo-icon, [data-brand]';
        const candidates = [...document.querySelectorAll(selector)];
        // Process outermost brand groups once, so nested names never get extra images.
        const roots = candidates.filter(element => !element.parentElement?.closest(selector));
        roots.forEach(root => {
            const icon = root.querySelector('.brand-icon, .logo-icon') ||
                [...root.querySelectorAll('.logo')].find(element => /^(CM|[◈🛡️⬡⚡\s]+)$/u.test(element.textContent.trim()));
            const title = root.querySelector('.brand-title, .brand-name');
            const target = icon || title || root;
            const images = [...root.querySelectorAll('img')];
            let image = images.find(img => img.classList.contains('shared-brand-logo') || /cyber-master-logo|logo/i.test(img.getAttribute('src') || ''));
            // Only remove brand images; illustrations elsewhere in a brand section stay intact.
            images.filter(img => img !== image && (img.className.includes('shared-brand') || /cyber-master-logo|logo/i.test(img.getAttribute('src') || ''))).forEach(img => img.remove());
            if (!image) image = document.createElement('img');
            image.src = logoSrc;
            image.alt = 'Cyber Master logo';
            image.removeAttribute('onerror');
            image.style.removeProperty('display');
            image.classList.add('shared-brand-logo');
            if (icon) {
                icon.replaceChildren(image);
                icon.classList.add('shared-brand-slot');
            } else if (!root.contains(image)) target.prepend(image);
            // Replace old diamond/shield placeholders while preserving styled brand text.
            const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
            const textNodes = [];
            while (walker.nextNode()) textNodes.push(walker.currentNode);
            textNodes.forEach(node => {
                if (!node.parentElement.closest('script, style')) node.nodeValue = node.nodeValue.replace(/[◈🛡️⬡⚡]/gu, '');
            });
            if (!root.classList.contains('logo-area')) target.classList.add('shared-brand-row');
            const fallback = root.querySelector('#fallbackLogo');
            if (fallback) fallback.style.display = 'none';
        });
    };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
})();
