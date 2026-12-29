/** Normal maps and screens keep more detail than colour maps. */
export const WEBP = name => ({ quality: /normal/.test(name) ? 92 : /screens/.test(name) ? 88 : 84, effort: 5, smartSubsample: true });
