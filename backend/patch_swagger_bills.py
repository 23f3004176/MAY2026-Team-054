import re

def patch_swagger():
    with open('docs/openapi.yaml', 'r', encoding='utf-8') as f:
        content = f.read()

    pagination_params = """
      - name: page
        in: query
        required: false
        schema:
          type: integer
          default: 1
        description: Page number for pagination.
      - name: per_page
        in: query
        required: false
        schema:
          type: integer
          default: 20
        description: Number of items per page.
"""
    
    # Add pagination to /api/v1/bills: GET
    # Usually it's:
    #       - name: status
    #         in: query ...
    if "name: page" not in content.split("/api/v1/bills:")[1].split("/api/v1/bills/generate:")[0]:
        content = re.sub(
            r"(  /api/v1/bills:\n    get:\n.*?      parameters:\n)(      - name: status\n.*?description: Filter bills by status.\n)",
            r"\1" + pagination_params[1:] + r"\2",
            content,
            count=1
        )
        print("Patched /api/v1/bills pagination")

    # Add pagination to /api/v1/bills/my: GET
    my_bills_get_str = """  /api/v1/bills/my:
    get:
      operationId: getMyBills
      summary: Resident's own maintenance bills
      tags:
      - Epic 1 — Financial Management
      x-user-story: 1.3 (supporting)
      description: Scoped strictly to the caller's own flat via their JWT identity — a resident can never
        see another resident's bills through this endpoint (see GET /bills for the admin-wide equivalent).
        An unpaid bill's paid_on and payment_method fields are both null.
      parameters:""" + pagination_params + """      security:"""

    if "parameters:\n      - name: page" not in content.split("/api/v1/bills/my:")[1].split("/api/v1/bills/{bill_id}/pay:")[0]:
        content = re.sub(
            r"  /api/v1/bills/my:\n    get:\n.*?description:.*?\n      security:",
            my_bills_get_str,
            content,
            flags=re.DOTALL,
            count=1
        )
        print("Patched /api/v1/bills/my pagination")

    # For AI Forecast Opening Balance
    # Add opening_balance to /api/v1/ai/finance/forecast
    if "opening_balance:" not in content.split("/api/v1/ai/finance/forecast:")[1].split("/api/v1/ai/receipts/scan:")[0]:
        content = re.sub(
            r"(                  method: linear_regression\n)",
            r"\1                  opening_balance: 50000.0\n",
            content,
            count=1
        )
        content = re.sub(
            r"(                  projected_collections:\n                  - 4700.0\n                  - 4950.0\n                  - 5200.0\n)",
            r"\1                  projected_balances:\n                  - 24850.0\n                  - -5900.0\n                  - -42250.0\n",
            content,
            count=1
        )
        print("Patched forecast response")

    with open('docs/openapi.yaml', 'w', encoding='utf-8') as f:
        f.write(content)

if __name__ == '__main__':
    patch_swagger()
