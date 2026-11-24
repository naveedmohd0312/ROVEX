/**
 * The backend professional profile has: job_title, company, years_of_experience, professional_bio.
 * It has no employment-status field and no work-experience list yet, so for now the UI stores:
 *   - "not employed right now" as the company value NOT_EMPLOYED
 *   - past companies and experience as a marked section at the end of the bio
 * When the backend gets real fields (see BACKEND_GAPS.md) only this file needs to change.
 */
export const NOT_EMPLOYED = 'Not currently employed';
const MARK = '\n\n--- Past experience ---\n';

export function splitBio(raw = '') {
  const i = raw.indexOf(MARK);
  if (i === -1) return { bio: raw, past: '' };
  return { bio: raw.slice(0, i), past: raw.slice(i + MARK.length) };
}

export function joinBio(bio = '', past = '') {
  const b = bio.trim(); const p = past.trim();
  return p ? `${b}${MARK}${p}` : b;
}

export function employmentOf(company = '') {
  return company === NOT_EMPLOYED ? 'between' : 'working';
}
