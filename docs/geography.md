# Geography / 地理資訊 / 地理情報

Coordinates use WGS84 decimal degrees (EPSG:4326); latitude first, longitude second in CLI. GeoJSON, if added later, uses longitude then latitude. Valid ranges: latitude -90 to 90, longitude -180 to 180. Numeric values must be finite and cannot be booleans.

A temple's geo object records latitude, longitude, crs, status (proposed/verified/rejected), public source URLs, accessed_date, reviewer, point_type (unspecified/entrance/building_center/site_center), and accuracy_m (nullable). Do not invent accuracy or imply a point is the entrance unless established. Verified coordinates require human review. Source precision is not physical accuracy.

Seven initial public-source coordinates are proposed (not field-verified); remaining four are null. Nanhai Temple and Jiawang Temple have conflicting public-source coordinates, so leave both null until checked. Xuanji Temple and Tianchao Temple need direct coordinate evidence. Do not infer a temple location from nearby properties or a similar name.

Conflicts to investigate:
- Nanhai Temple: https://religion.olc.tw/%E5%B1%8F%E6%9D%B1%E7%B8%A3/4d468be1-14c3-429f-a447-f2c298ab48a8/index.html and https://god.novice.tw/temple/南海寺-觀音佛祖-阿彌陀佛-屏東縣屏東市
- Jiawang Temple: https://religion.olc.tw/%E5%B1%8F%E6%9D%B1%E7%B8%A3/cdfa911e-b2fc-47cd-bd5d-e291323b5a07/index.html and https://god.novice.tw/temple/屏東市嘉王宮-屏東縣屏東市

## Distance

Python uses the Haversine formula (mean Earth radius 6371.0088 km). Results are approximate surface straight-line distance, not walking/driving distance, elevation-adjusted distance or travel time. Filtering and sorting occur before rounding; nearby returns skipped IDs to make incomplete coverage explicit. Verified coordinates only by default; pass --include-drafts to intentionally use proposed coordinates. Rejected coordinates are excluded.

```sh
python3 faith.py distance taiwan-pingdong_pingdong-cifeng-gong taiwan-pingdong_pingdong-yuhuang-gong --include-drafts
python3 faith.py nearby --lat 22.670956 --lon 120.486282 --radius-km 5 --include-drafts
```

The example origin is a public temple, not a person's location. Do not commit personal GPS or exact home coordinates. No network, routing API, paid service or GPS permission is required for these calculations. Routing and map UI are future work.
