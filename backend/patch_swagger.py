import re

def patch_swagger():
    with open('docs/openapi.yaml', 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Add pagination to /api/v1/complaints GET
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
    if "name: page" not in content.split("/api/v1/complaints:")[1].split("/api/v1/complaints/{complaint_id}:")[0]:
        content = re.sub(
            r"(      - name: status\n.*?description: Filter by complaint status.\n)",
            r"\1" + pagination_params[1:],
            content,
            count=1
        )
        print("Patched complaints pagination")

    # 2. Add /api/v1/complaints/{complaint_id}/reassign
    reassign_endpoint = """
  /api/v1/complaints/{complaint_id}/reassign:
    patch:
      operationId: reassignComplaint
      summary: Manual complaint reassignment
      tags:
      - Epic 3 — Complaint & Work Management
      x-user-story: '3.x'
      description: Manually reassign a complaint to a different vendor.
      parameters:
      - name: complaint_id
        in: path
        required: true
        schema:
          type: integer
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [vendor_id]
              properties:
                vendor_id:
                  type: integer
                remarks:
                  type: string
      security:
      - bearerAuth: []
      responses:
        '200':
          description: Complaint reassigned successfully.
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/SuccessEnvelope'
"""
    if "/api/v1/complaints/{complaint_id}/reassign:" not in content:
        content = content.replace("  /api/v1/couriers:", reassign_endpoint[1:] + "  /api/v1/couriers:")
        print("Patched complaints reassign")

    with open('docs/openapi.yaml', 'w', encoding='utf-8') as f:
        f.write(content)

if __name__ == '__main__':
    patch_swagger()
