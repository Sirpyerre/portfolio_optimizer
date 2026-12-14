export function publicUrl(value: string) {
  const url = new URL(value);
  if (url.protocol !== 'https:' || url.username || url.password) {
    throw new Error(
      'PUBLIC_REPOSITORY_URL must be an HTTPS URL without credentials.',
    );
  }
  return url.href;
}
