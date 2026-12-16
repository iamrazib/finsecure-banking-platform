export function formatMoney(
  value: string,
  currency = "BDT"
): string {

  const match =
    /^(-?)(\d+)(?:\.(\d{1,2}))?$/.exec(value);

  if (!match) {
    return "—";
  }

  const [, sign, integer, fraction = ""] =
    match;

  const formattedInteger =
    new Intl.NumberFormat("en-BD")
      .format(BigInt(integer));

  const formattedFraction =
    fraction.padEnd(2, "0");

  const symbol =
    currency === "BDT"
      ? "৳"
      : currency;

  return (
    `${symbol} ${sign}` +
    `${formattedInteger}.${formattedFraction}`
  );
}


export function formatLabel(
  value: string
): string {

  return value

    .toLowerCase()

    .split("_")

    .map(
      (word) =>
        word.charAt(0).toUpperCase() +
        word.slice(1)
    )

    .join(" ");
}


export function formatDateTime(
  value: string | null
): string {

  if (!value) {
    return "—";
  }

  // SQL Server DATETIME2 values in
  // FinSecure represent UTC timestamps.

  const normalized =
    /(?:Z|[+-]\d{2}:\d{2})$/i.test(value)
      ? value
      : `${value}Z`;

  const date = new Date(normalized);

  if (Number.isNaN(date.getTime())) {
    return "—";
  }

  return new Intl.DateTimeFormat(
    "en-GB",
    {
      dateStyle: "medium",
      timeStyle: "short",
      timeZone: "Asia/Dhaka",
    }
  ).format(date);
}