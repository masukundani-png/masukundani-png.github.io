export const formatDateZA = (value: string | Date) =>
  new Intl.DateTimeFormat('en-ZA', { day: '2-digit', month: '2-digit', year: 'numeric', timeZone: 'Africa/Johannesburg' }).format(new Date(value))

export const formatZAR = (value: number) =>
  new Intl.NumberFormat('en-ZA', { style: 'currency', currency: 'ZAR', maximumFractionDigits: 0 }).format(value)
