/* Shared Cyber Master logo for all main application pages. */
document.addEventListener('DOMContentLoaded', () => {
    const logoSrc = 'assets/images/cyber-master-logo.jpg';
    const logoAlt = 'Cyber Master logo';

    const styles = document.createElement('style');
    styles.textContent = `
        .shared-brand-logo, .shared-brand-icon, .shared-brand-title-logo {
            display: inline-block;
            width: 36px;
            height: 36px;
            flex: 0 0 36px;
            object-fit: cover;
            vertical-align: middle;
            border-radius: 50%;
            border: 1px solid rgba(0, 234, 255, .72);
            box-shadow: 0 0 14px rgba(0, 234, 255, .48);
        }
        .shared-brand-icon { width: 42px; height: 42px; }
        .shared-brand-title-logo { width: 48px; height: 48px; margin-right: 12px; }
        .logo, .footer-logo, .brand-title, .brand-name {
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .brand-icon, .logo-icon { display: inline-flex; align-items: center; justify-content: center; }
    `;
    document.head.append(styles);

    const makeLogo = (className = 'shared-brand-logo') => {
        const image = document.createElement('img');
        image.src = logoSrc;
        image.alt = logoAlt;
        image.className = className;
        return image;
    };

    const addLogo = (element, className) => {
        if (element && !element.querySelector('img')) {
            element.prepend(makeLogo(className));
        }
    };

    document.querySelectorAll('.logo-area img').forEach((image) => {
        image.src = logoSrc;
        image.alt = logoAlt;
        image.removeAttribute('onerror');
    });

    document.querySelectorAll('.logo, .footer-logo').forEach((element) => {
        addLogo(element, 'shared-brand-logo');
    });

    document.querySelectorAll('.brand-icon, .logo-icon').forEach((element) => {
        element.replaceChildren(makeLogo('shared-brand-icon'));
    });

    document.querySelectorAll('.brand-title, .brand-name').forEach((element) => {
        addLogo(element, 'shared-brand-title-logo');
    });
});
