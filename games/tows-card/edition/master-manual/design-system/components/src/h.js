// The bundle reads React from the page (window.React); nothing is imported.
export const h = (...args) => window.React.createElement(...args);
export const Fragment = Symbol.for('react.fragment');
export const cx = (...parts) => parts.filter(Boolean).join(' ');
