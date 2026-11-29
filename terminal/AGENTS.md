# For an AI agent building a terminal or research tool
1. Copy `pops4_boards.py` (standard library only). `b = Boards("your-tool/1.0")`.
2. Company: `b.company("CLX")`. Show `figures_for_year_ended`; if `behind_newest_report` is true, say so.
3. What is new: `rows, cursor = b.changes(cursor)`. Store the cursor. Rows can repeat; deduplicate by `id`. If it raises for a gap, read the SEC daily index for the missing days.
4. Forecasts sealed before results: `b.forecasts("GEF")`. States are open, hit, miss and void. Show misses.
5. Merger terms: `b.deal_terms("VRNS")`, each with the sentence quoted and the proxy linked.
6. Before counting sources, suppliers or models as separate: `b.how_many_really([...])`. Before reading a table number by number: `b.examine(columns)`. No AI inside; what you send is not kept.
7. Keep apart what a company reported, what was derived, and what is forecast. Link the filing. Credit "POPS4, Edgar & Edgarette". Not advice.
Pace: the feed once a minute at most; mathematics 4 a minute. Over MCP: https://www.pops4.com/boards/mcp and https://pops4-tansaku.billing-010.workers.dev/mcp
