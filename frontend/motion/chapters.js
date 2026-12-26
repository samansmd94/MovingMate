export const boundaries = [0, .15, .35, .55, .8, .95]

export function chapterAt(progress) {
  return boundaries.filter(boundary => progress >= boundary).length
}
