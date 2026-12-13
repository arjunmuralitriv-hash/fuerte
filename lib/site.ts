/** Company facts used across the site. Values marked CONFIRM in the requirements checklist stay null until supplied. */
export const SITE = {
  url: process.env.NEXT_PUBLIC_SITE_URL ?? "https://www.fuertetechnologies.com",
  phoneDisplay: "+974 3036 5599",
  phoneHref: "tel:+97430365599",
  whatsappNumber: "97430365599",
  // Confirmed in the client's "Website Requirements & Action Checklist" (14 Dec 2026): legal name, CR, licence and
  // establishment card numbers, year founded, office hours, both mailboxes, and +974 3036 5599 for calls and WhatsApp.
  // The legal form (e.g. W.L.L.) and the privacy/security/support mailboxes are still to confirm.
  legalName: "Fuerte Technologies and Contracting Services" as string | null,
  email: "contact@fuertetechnologies.com" as string | null,
  operationsEmail: "operations@fuertetechnologies.com",
  crNumber: "194350" as string | null,
  tradeLicence: "255370",
  establishmentCard: "17254934",
  founded: 2023,
  hours: { en: "Sunday to Thursday, 8:00 to 18:00", ar: "من الأحد إلى الخميس، 8:00 إلى 18:00" } as Record<"en" | "ar", string> | null,
  geo: { latitude: 25.2685, longitude: 51.5323 }, // Umm Ghuwailina, approximate until the office pin is confirmed
} as const;

export function whatsappHref(message?: string) {
  return `https://wa.me/${SITE.whatsappNumber}${message ? `?text=${encodeURIComponent(message)}` : ""}`;
}

/** Last path segment, used as the service key passed to the RFQ form. */
export function serviceKey(slug: string) {
  return slug.split("/").filter(Boolean).pop() ?? "";
}
