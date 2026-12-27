# AI Evaluation Project Pricing and Margin Sensitivity Model

Prices a 600-task evaluation project from scratch: 540 expert hours, 189
review hours, QA, project management, tooling and 5% contingency.

Finding: total cost INR 10.32 lakh (expert cost 49.7% of it); quote for 35%
gross margin is INR 15.87 lakh, INR 2,645 per task against INR 1,720 cost.
Expert rate +10% cuts margin to 31.6%, but hours per task +15% cuts it to
27.3%, and both together to 23.4%. Lesson: protect the hours assumption in
the quote (pilot timing, buffer, re-price trigger) before negotiating rate.
Expert rate could rise to about INR 1,370/hour before margin hits a 20% floor.

Run: `python3 pricing_margin_model.py` · Excel: `pricing_margin_model.xlsx`
