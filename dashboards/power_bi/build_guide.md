# Power BI build guide

A build kit for Power BI Desktop (Windows). A finished `.pbix` file is not included. The working dashboard in this repository is [`tutor_supply_dashboard.html`](../tutor_supply_dashboard.html).

## 1. Load

Get data > Blank query > Advanced editor. Use this pattern for `requests` and `tutors`, and change the folder path:

```powerquery
let
    Source = Csv.Document(Binary.Decompress(File.Contents("C:\tutor-supply-demand-analysis\data\processed\requests.csv.gz"), Compression.GZip), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Headers, {{"requested_at", type datetime}, {"month", type date}, {"filled", Int64.Type}, {"open_tutors", Int64.Type}, {"offers", Int64.Type}, {"offers_open", Int64.Type}, {"slot_hour_local", Int64.Type}, {"hours_to_allot", type number}, {"first_package_usd", type number}}, "en-US")
in
    Typed
```

## 2. Model

Create the `Date` table from [`measures.dax`](measures.dax), mark it as a date table and relate `Date[Date]` to `requests[month]`. `tutors` stands alone.

## 3. Pages

| Page | Visuals |
|---|---|
| Overview | Cards for each measure, Fill Rate by month, misses by `miss_reason` |
| Cover | Matrix of `region` by `slot_hour_local` with Open Tutors per Request and a colour scale |
| Subjects | Table with Fill Rate, Missed and Open Tutors per Request, drill to region and time block |
| Tutors | Utilisation, offers per week, idle tutors |

## 4. Check your build

| Measure, all months | Expected |
|---|---:|
| Requests | 19,368 |
| Fill Rate | 81.6% |
| Offers per Request | 12.2 |
| Offers to Open Tutors % | 13.7% |
| Open Tutors per Request | 17.0 |
