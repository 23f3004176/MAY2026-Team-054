# Habitia — Complete API Test Case Matrix

Team 054 (CosTan). 199 automated tests, all passing.
Run with: `python -m pytest -v --cov=app --cov-report=term-missing`

| Case ID | Category | Endpoint / Component | Scenario | Expected Result | Test Function |
|---|---|---|---|---|---|
| AUTH-001 | Integration | POST /api/v1/auth/login | Login success returns token and role | 200 Success | test_login_success_returns_token_and_role |
| AUTH-002 | Integration | POST /api/v1/auth/login | Login wrong password returns 401 generic message | 401 Error | test_login_wrong_password_returns_401_generic_message |
| AUTH-003 | Integration | POST /api/v1/auth/login | Login unknown email returns same generic 401 | 401 Error | test_login_unknown_email_returns_same_generic_401 |
| AUTH-004 | Integration | POST /api/v1/auth/login | Login missing fields returns 400 with field details | 400 Error | test_login_missing_fields_returns_400_with_field_details |
| AUTH-005 | Integration | POST /api/v1/auth/login | Login malformed email returns 400 | 400 Error | test_login_malformed_email_returns_400 |
| AUTH-006 | Integration | GET /api/v1/auth/me | Me without token returns 401 | 401 Error | test_me_without_token_returns_401 |
| AUTH-007 | Integration | GET /api/v1/auth/me | Me with valid token returns own profile | 200 Success | test_me_with_valid_token_returns_own_profile |
| AUTH-008 | Integration | GET /api/v1/auth/me | Me with garbage token returns 401 | 401 Error | test_me_with_garbage_token_returns_401 |
| FIN-001 | Integration | POST /api/v1/expenses | Treasurer can create expense | 201 Success | test_treasurer_can_create_expense |
| FIN-002 | Integration | POST /api/v1/expenses | Expense defaults to not ai categorized | Success / Assertions pass | test_expense_defaults_to_not_ai_categorized |
| FIN-003 | Integration | POST /api/v1/expenses | Expense can be flagged ai categorized | Success / Assertions pass | test_expense_can_be_flagged_ai_categorized |
| FIN-004 | Integration | POST /api/v1/expenses | Resident cannot create expense | 403 Error | test_resident_cannot_create_expense |
| FIN-005 | Integration | POST /api/v1/expenses | Create expense with unknown category returns 400 | 400 Error | test_create_expense_with_unknown_category_returns_400 |
| FIN-006 | Integration | POST /api/v1/expenses | Create expense with negative amount returns 400 | 400 Error | test_create_expense_with_negative_amount_returns_400 |
| FIN-007 | Integration | GET /api/v1/expenses | Secretary can list expenses | 200 Success | test_secretary_can_list_expenses |
| FIN-008 | Integration | GET /api/v1/finance/dashboard | Committee member can view dashboard | 200 Success | test_committee_member_can_view_dashboard |
| FIN-009 | Integration | GET /api/v1/finance/dashboard | Resident cannot view dashboard | 403 Error | test_resident_cannot_view_dashboard |
| FIN-010 | Integration | GET /api/v1/bills/my | Resident sees only their own bills | Success / Assertions pass | test_resident_sees_only_their_own_bills |
| FIN-011 | Integration | POST /api/v1/bills/<id>/pay | Resident can pay a pending bill | 201 Success | test_resident_can_pay_a_pending_bill |
| FIN-012 | Integration | GET /api/v1/bills/my | Unpaid bill has null payment fields | Success / Assertions pass | test_unpaid_bill_has_null_payment_fields |
| FIN-013 | Integration | POST /api/v1/bills/<id>/pay | Paying an already paid bill returns 409 | 409 Error | test_paying_an_already_paid_bill_returns_409 |
| FIN-014 | Integration | POST /api/v1/bills/<id>/pay | Resident cannot pay another residents bill | 404 Error | test_resident_cannot_pay_another_residents_bill |
| FIN-015 | Integration | POST /api/v1/bills/<id>/pay | Pay bill with invalid payment method returns 400 | 400 Error | test_pay_bill_with_invalid_payment_method_returns_400 |
| SEC-001 | Integration | POST /api/v1/visitor-passes | Resident can create visitor pass and receives otp | 201 Success | test_resident_can_create_visitor_pass_and_receives_otp |
| SEC-002 | Integration | POST /api/v1/visitor-passes | Create visitor pass missing visit date returns 400 | 400 Error | test_create_visitor_pass_missing_visit_date_returns_400 |
| SEC-003 | Integration | GET /api/v1/visitor-passes | Security can list visitor passes without seeing otp | 200 Success | test_security_can_list_visitor_passes_without_seeing_otp |
| SEC-004 | Integration | POST /api/v1/visitor-passes/<id>/verify-otp | Security verifies correct otp and pass becomes verified | 200 Success | test_security_verifies_correct_otp_and_pass_becomes_verified |
| SEC-005 | Integration | POST /api/v1/visitor-passes/<id>/verify-otp | Security rejects incorrect otp | 400 Error | test_security_rejects_incorrect_otp |
| SEC-006 | Integration | POST /api/v1/visitor-passes/<id>/verify-otp | Verifying already verified pass returns 409 | 409 Error | test_verifying_already_verified_pass_returns_409 |
| SEC-007 | Integration | POST /api/v1/visitor-passes/9999/verify-otp | Verify otp on nonexistent pass returns 404 | 404 Error | test_verify_otp_on_nonexistent_pass_returns_404 |
| SEC-008 | Integration | POST /api/v1/visitor-passes/1/verify-otp | Resident cannot verify otp | 403 Error | test_resident_cannot_verify_otp |
| SEC-009 | Integration | POST /api/v1/couriers | Security can log courier for known flat | 201 Success | test_security_can_log_courier_for_known_flat |
| SEC-010 | Integration | POST /api/v1/couriers | Log courier for unknown flat returns 400 | 400 Error | test_log_courier_for_unknown_flat_returns_400 |
| SEC-011 | Integration | GET /api/v1/couriers | Resident only sees own couriers | Success / Assertions pass | test_resident_only_sees_own_couriers |
| SEC-012 | Integration | PATCH /api/v1/couriers/<id>/collect | Security can mark courier collected | 200 Success | test_security_can_mark_courier_collected |
| SEC-013 | Integration | PATCH /api/v1/couriers/<id>/collect | Collecting already collected courier returns 409 | 409 Error | test_collecting_already_collected_courier_returns_409 |
| SEC-014 | Integration | PATCH /api/v1/couriers/9999/collect | Collect nonexistent courier returns 404 | 404 Error | test_collect_nonexistent_courier_returns_404 |
| SEC-015 | Integration | POST /api/v1/visitor-passes | Resident can create recurring pass with persistent code | 201 Success | test_resident_can_create_recurring_pass_with_persistent_code |
| SEC-016 | Integration | POST /api/v1/visitor-passes | Recurring pass requires valid until | 400 Error | test_recurring_pass_requires_valid_until |
| SEC-017 | Integration | POST /api/v1/visitor-passes/<id>/verify-otp | Security can verify recurring pass repeatedly | 200 Success | test_security_can_verify_recurring_pass_repeatedly |
| SEC-018 | Integration | POST /api/v1/visitor-passes/<id>/verify-otp | Expired recurring pass is rejected | 409 Error | test_expired_recurring_pass_is_rejected |
| SEC-019 | Integration | POST /api/v1/visitor-passes/walk-in | Security can log walkin visitor already verified | 201 Success | test_security_can_log_walkin_visitor_already_verified |
| SEC-020 | Integration | POST /api/v1/visitor-passes/walk-in | Walkin visitor for unknown flat returns 400 | 400 Error | test_walkin_visitor_for_unknown_flat_returns_400 |
| SEC-021 | Integration | POST /api/v1/visitor-passes/walk-in | Resident cannot log walkin visitor | 403 Error | test_resident_cannot_log_walkin_visitor |
| SEC-022 | Integration | PATCH /api/v1/visitor-passes/<id>/mark-inside | Security can mark verified pass as inside | 200 Success | test_security_can_mark_verified_pass_as_inside |
| SEC-023 | Integration | PATCH /api/v1/visitor-passes/<id>/mark-inside | Marking unverified pass as inside returns 409 | 409 Error | test_marking_unverified_pass_as_inside_returns_409 |
| CMP-001 | Integration | POST /api/v1/complaints | Resident can raise complaint and it is auto routed | 201 Success | test_resident_can_raise_complaint_and_it_is_auto_routed |
| CMP-002 | Integration | POST /api/v1/complaints | Complaint with no mapped vendor is left unassigned | 201 Success | test_complaint_with_no_mapped_vendor_is_left_unassigned |
| CMP-003 | Integration | POST /api/v1/complaints | Raise complaint with unknown category returns 400 | 400 Error | test_raise_complaint_with_unknown_category_returns_400 |
| CMP-004 | Integration | POST /api/v1/complaints | Raise complaint with short title returns 400 | 400 Error | test_raise_complaint_with_short_title_returns_400 |
| CMP-005 | Integration | POST /api/v1/complaints | Treasurer cannot raise complaint | 403 Error | test_treasurer_cannot_raise_complaint |
| CMP-006 | Integration | GET /api/v1/complaints | Resident sees only their own complaints | Success / Assertions pass | test_resident_sees_only_their_own_complaints |
| CMP-007 | Integration | GET /api/v1/complaints | Secretary sees complaints from all residents | Success / Assertions pass | test_secretary_sees_complaints_from_all_residents |
| CMP-008 | Integration | GET /api/v1/complaints | Complaints can be filtered by status | 200 Success | test_complaints_can_be_filtered_by_status |
| CMP-009 | Integration | GET /api/v1/complaints/<id> | Resident cannot view another residents complaint by id | 404 Error | test_resident_cannot_view_another_residents_complaint_by_id |
| CMP-010 | Integration | GET /api/v1/complaints/<id> | Secretary can view any complaint by id | 200 Success | test_secretary_can_view_any_complaint_by_id |
| CMP-011 | Integration | PATCH /api/v1/complaints/<id> | Secretary can update complaint status with remarks | 200 Success | test_secretary_can_update_complaint_status_with_remarks |
| CMP-012 | Integration | PATCH /api/v1/complaints/1 | Resident cannot update complaint | 403 Error | test_resident_cannot_update_complaint |
| CMP-013 | Integration | PATCH /api/v1/complaints/<id> | Update complaint with invalid status returns 400 | 400 Error | test_update_complaint_with_invalid_status_returns_400 |
| CMP-014 | Integration | PATCH /api/v1/complaints/9999 | Update nonexistent complaint returns 404 | 404 Error | test_update_nonexistent_complaint_returns_404 |
| COM-001 | Integration | POST /api/v1/announcements | Secretary can create announcement | 201 Success | test_secretary_can_create_announcement |
| COM-002 | Integration | POST /api/v1/announcements | Committee can create announcement with committee author label | 201 Success | test_committee_can_create_announcement_with_committee_author_label |
| COM-003 | Integration | POST /api/v1/announcements | Resident cannot create announcement | 403 Error | test_resident_cannot_create_announcement |
| COM-004 | Integration | POST /api/v1/announcements | Create announcement missing body returns 400 | 400 Error | test_create_announcement_missing_body_returns_400 |
| COM-005 | Integration | GET /api/v1/announcements | Any role can list announcements pinned first | 200 Success | test_any_role_can_list_announcements_pinned_first |
| COM-006 | Integration | POST /api/v1/documents | Secretary can upload pdf document | 201 Success | test_secretary_can_upload_pdf_document |
| COM-007 | Integration | POST /api/v1/documents | Resident cannot upload document | 403 Error | test_resident_cannot_upload_document |
| COM-008 | Integration | POST /api/v1/documents | Upload disallowed extension returns 400 | 400 Error | test_upload_disallowed_extension_returns_400 |
| COM-009 | Integration | POST /api/v1/documents | Upload missing file returns 400 | 400 Error | test_upload_missing_file_returns_400 |
| COM-010 | Integration | POST /api/v1/documents | Upload missing category returns 400 | 400 Error | test_upload_missing_category_returns_400 |
| COM-011 | Integration | GET /api/v1/documents/<id>/download | Any role can list and download documents | 200 Success | test_any_role_can_list_and_download_documents |
| COM-012 | Integration | GET /api/v1/documents/9999/download | Download nonexistent document returns 404 | 404 Error | test_download_nonexistent_document_returns_404 |
| COM-013 | Integration | POST /api/v1/polls | Committee can create poll | 201 Success | test_committee_can_create_poll |
| COM-014 | Integration | POST /api/v1/polls | Resident cannot create poll | 403 Error | test_resident_cannot_create_poll |
| COM-015 | Integration | POST /api/v1/polls | Poll with duplicate options returns 400 | 400 Error | test_poll_with_duplicate_options_returns_400 |
| COM-016 | Integration | POST /api/v1/polls | Poll with only one option returns 400 | 400 Error | test_poll_with_only_one_option_returns_400 |
| COM-017 | Integration | POST /api/v1/polls/<id>/vote | Resident can vote once | 200 Success | test_resident_can_vote_once |
| COM-018 | Integration | POST /api/v1/polls/<id>/vote | Voting twice returns 409 | 409 Error | test_voting_twice_returns_409 |
| COM-019 | Integration | POST /api/v1/polls/<id>/vote | Voting invalid option id returns 400 | 400 Error | test_voting_invalid_option_id_returns_400 |
| COM-020 | Integration | POST /api/v1/polls/<id>/vote | Voting on closed poll returns 409 | 409 Error | test_voting_on_closed_poll_returns_409 |
| COM-021 | Integration | GET /api/v1/polls | Voted flag is per user not global | Success / Assertions pass | test_voted_flag_is_per_user_not_global |
| OPS-001 | Integration | POST /api/v1/staff | Secretary can add staff member | 201 Success | test_secretary_can_add_staff_member |
| OPS-002 | Integration | POST /api/v1/staff | Resident cannot add staff member | 403 Error | test_resident_cannot_add_staff_member |
| OPS-003 | Integration | POST /api/v1/staff | Add staff with invalid shift returns 400 | 400 Error | test_add_staff_with_invalid_shift_returns_400 |
| OPS-004 | Integration | PATCH /api/v1/staff/<id>/toggle-present | Secretary can toggle staff presence | Success / Assertions pass | test_secretary_can_toggle_staff_presence |
| OPS-005 | Integration | PATCH /api/v1/staff/9999/toggle-present | Toggle nonexistent staff returns 404 | 404 Error | test_toggle_nonexistent_staff_returns_404 |
| OPS-006 | Integration | GET /api/v1/staff | Secretary can list staff | 200 Success | test_secretary_can_list_staff |
| OPS-007 | Integration | POST /api/v1/utility-readings | Secretary can log meter reading with derived unit and consumption | 201 Success | test_secretary_can_log_meter_reading_with_derived_unit_and_consumption |
| OPS-008 | Integration | POST /api/v1/utility-readings | Electricity reading derives kwh unit | Success / Assertions pass | test_electricity_reading_derives_kwh_unit |
| OPS-009 | Integration | POST /api/v1/utility-readings | Duplicate reading for same block type month returns 409 | 409 Error | test_duplicate_reading_for_same_block_type_month_returns_409 |
| OPS-010 | Integration | POST /api/v1/utility-readings | Current reading below previous returns 400 | 400 Error | test_current_reading_below_previous_returns_400 |
| OPS-011 | Integration | GET /api/v1/utility-readings | Resident cannot view meter readings | 403 Error | test_resident_cannot_view_meter_readings |
| OPS-012 | Integration | PATCH /api/v1/utility-readings/<id> | Secretary can update current reading | 200 Success | test_secretary_can_update_current_reading |
| OPS-013 | Integration | POST /api/v1/work-items | Secretary can create work item against existing vendor | 201 Success | test_secretary_can_create_work_item_against_existing_vendor |
| OPS-014 | Integration | POST /api/v1/work-items | Create work item with unknown vendor returns 400 | 400 Error | test_create_work_item_with_unknown_vendor_returns_400 |
| OPS-015 | Integration | PATCH /api/v1/work-items/<id>/progress | Committee can view but not update work items | 403 Error | test_committee_can_view_but_not_update_work_items |
| OPS-016 | Integration | GET /api/v1/work-items | Resident cannot view work items | 403 Error | test_resident_cannot_view_work_items |
| OPS-017 | Integration | PATCH /api/v1/work-items/<id>/progress | Progress reaching 100 marks status done | Success / Assertions pass | test_progress_reaching_100_marks_status_done |
| OPS-018 | Integration | PATCH /api/v1/work-items/<id>/progress | Progress update out of range returns 400 | 400 Error | test_progress_update_out_of_range_returns_400 |
| OPS-019 | Integration | PATCH /api/v1/work-items/9999/progress | Update progress on nonexistent work item returns 404 | 404 Error | test_update_progress_on_nonexistent_work_item_returns_404 |
| AI-001 | Integration | POST /api/v1/ai/chat | Chat without api key returns 503 | 503 Error | test_chat_without_api_key_returns_503 |
| AI-002 | Integration | POST /api/v1/ai/chat | Chat missing message returns 400 | 400 Error | test_chat_missing_message_returns_400 |
| AI-003 | Integration | POST /api/v1/ai/chat | Chat with configured key returns reply | 200 Success | test_chat_with_configured_key_returns_reply |
| AI-004 | Integration | POST /api/v1/ai/chat | Chat surfaces rate limit as 503 | 503 Error | test_chat_surfaces_rate_limit_as_503 |
| AI-005 | Integration | POST /api/v1/ai/chat | Chat handles malformed provider response as 503 | 503 Error | test_chat_handles_malformed_provider_response_as_503 |
| AI-006 | Integration | POST /api/v1/ai/chat | Treasurer cannot use chat wrong endpoint role not restricted | 503 Error | test_treasurer_cannot_use_chat_wrong_endpoint_role_not_restricted |
| AI-007 | Integration | POST /api/v1/ai/receipts/scan | Receipt scan strips markdown fences and parses json | 200 Success | test_receipt_scan_strips_markdown_fences_and_parses_json |
| AI-008 | Integration | POST /api/v1/ai/receipts/scan | Receipt scan normalizes unknown category to null | 200 Success | test_receipt_scan_normalizes_unknown_category_to_null |
| AI-009 | Integration | POST /api/v1/ai/receipts/scan | Receipt scan rejects disallowed mime type | 400 Error | test_receipt_scan_rejects_disallowed_mime_type |
| AI-010 | Integration | POST /api/v1/ai/receipts/scan | Receipt scan requires file | 400 Error | test_receipt_scan_requires_file |
| AI-011 | Integration | POST /api/v1/ai/receipts/scan | Resident cannot use receipt scanner | 403 Error | test_resident_cannot_use_receipt_scanner |
| AI-012 | Integration | GET /api/v1/ai/finance/forecast | Forecast works without any api key configured | 200 Success | test_forecast_works_without_any_api_key_configured |
| AI-013 | Integration | GET /api/v1/ai/finance/forecast | Forecast respects periods ahead param | 200 Success | test_forecast_respects_periods_ahead_param |
| AI-014 | Integration | GET /api/v1/ai/finance/forecast | Resident cannot view forecast | 403 Error | test_resident_cannot_view_forecast |
| AI-015 | Integration | POST /api/v1/ai/reports/financial-summary | Financial summary uses real dashboard data | 200 Success | test_financial_summary_uses_real_dashboard_data |
| AI-016 | Integration | POST /api/v1/ai/reports/mom | Mom generation returns structured json | 200 Success | test_mom_generation_returns_structured_json |
| AI-017 | Integration | POST /api/v1/ai/reports/mom | Mom generation notes too short returns 400 | 400 Error | test_mom_generation_notes_too_short_returns_400 |
| AI-018 | Integration | POST /api/v1/ai/reports/mom | Resident cannot generate mom | 403 Error | test_resident_cannot_generate_mom |
| ONB-001 | Integration | GET /api/v1/society | Secretary can view society | 200 Success | test_secretary_can_view_society |
| ONB-002 | Integration | PATCH /api/v1/society | Secretary can update society | 200 Success | test_secretary_can_update_society |
| ONB-003 | Integration | GET /api/v1/society | Resident cannot view society | 403 Error | test_resident_cannot_view_society |
| ONB-004 | Integration | POST /api/v1/flats | Secretary can create flat | 201 Success | test_secretary_can_create_flat |
| ONB-005 | Integration | POST /api/v1/flats | Duplicate flat number returns 409 | 409 Error | test_duplicate_flat_number_returns_409 |
| ONB-006 | Integration | PATCH /api/v1/flats/<id> | Secretary can list and update flat | Success / Assertions pass | test_secretary_can_list_and_update_flat |
| ONB-007 | Integration | DELETE /api/v1/flats/<id> | Secretary can delete unassigned flat | 204 Success | test_secretary_can_delete_unassigned_flat |
| ONB-008 | Integration | DELETE /api/v1/flats/<id> | Cannot delete flat with resident assigned | 409 Error | test_cannot_delete_flat_with_resident_assigned |
| ONB-009 | Integration | POST /api/v1/flats | Resident cannot manage flats | 403 Error | test_resident_cannot_manage_flats |
| ONB-010 | Integration | POST /api/v1/users | Secretary can create resident user with flat | 201 Success | test_secretary_can_create_resident_user_with_flat |
| ONB-011 | Integration | POST /api/v1/users | Creating resident without flat id returns 400 | 400 Error | test_creating_resident_without_flat_id_returns_400 |
| ONB-012 | Integration | POST /api/v1/users | Creating resident on already assigned flat returns 409 | 409 Error | test_creating_resident_on_already_assigned_flat_returns_409 |
| ONB-013 | Integration | POST /api/v1/users | Creating user with duplicate email returns 409 | 409 Error | test_creating_user_with_duplicate_email_returns_409 |
| ONB-014 | Integration | POST /api/v1/users | Secretary can create non resident user without flat | 201 Success | test_secretary_can_create_non_resident_user_without_flat |
| ONB-015 | Integration | GET /api/v1/users | Secretary can list users | 200 Success | test_secretary_can_list_users |
| ONB-016 | Integration | PATCH /api/v1/users/<id> | Secretary can suspend user | Success / Assertions pass | test_secretary_can_suspend_user |
| ONB-017 | Integration | POST /api/v1/users | Resident cannot create users | 403 Error | test_resident_cannot_create_users |
| ONB-018 | Integration | POST /api/v1/auth/change-password | Change password wrong current returns 400 | 400 Error | test_change_password_wrong_current_returns_400 |
| ONB-019 | Integration | POST /api/v1/auth/login | Change password success and new password works | 200 Success | test_change_password_success_and_new_password_works |
| ONB-020 | Integration | POST /api/v1/auth/change-password | Change password too short returns 400 | 400 Error | test_change_password_too_short_returns_400 |
| ONB-021 | Integration | PATCH /api/v1/auth/me | User can update own name and phone | 200 Success | test_user_can_update_own_name_and_phone |
| ONB-022 | Integration | PATCH /api/v1/auth/me | Profile update does not touch unspecified fields | Success / Assertions pass | test_profile_update_does_not_touch_unspecified_fields |
| ONB-023 | Integration | POST /api/v1/auth/forgot-password | Forgot password returns generic message for real email | 200 Success | test_forgot_password_returns_generic_message_for_real_email |
| ONB-024 | Integration | POST /api/v1/auth/forgot-password | Forgot password returns same generic message for unknown email | 200 Success | test_forgot_password_returns_same_generic_message_for_unknown_email |
| ONB-025 | Integration | POST /api/v1/auth/login | Reset password with valid token works | 200 Success | test_reset_password_with_valid_token_works |
| ONB-026 | Integration | POST /api/v1/auth/reset-password | Reset password token is one time use | 400 Error | test_reset_password_token_is_one_time_use |
| ONB-027 | Integration | POST /api/v1/auth/reset-password | Reset password with invalid token returns 400 | 400 Error | test_reset_password_with_invalid_token_returns_400 |
| CRUD-001 | Integration | PATCH /api/v1/expenses/<id> | Treasurer can update expense | 200 Success | test_treasurer_can_update_expense |
| CRUD-002 | Integration | PATCH /api/v1/expenses/<id> | Update expense with unknown category returns 400 | 400 Error | test_update_expense_with_unknown_category_returns_400 |
| CRUD-003 | Integration | DELETE /api/v1/expenses/<id> | Treasurer can delete expense | 204 Success | test_treasurer_can_delete_expense |
| CRUD-004 | Integration | DELETE /api/v1/expenses/<id> | Resident cannot update or delete expense | 403 Error | test_resident_cannot_update_or_delete_expense |
| CRUD-005 | Integration | PATCH /api/v1/staff/<id> | Secretary can update staff details | 200 Success | test_secretary_can_update_staff_details |
| CRUD-006 | Integration | DELETE /api/v1/staff/<id> | Secretary can delete staff | 204 Success | test_secretary_can_delete_staff |
| CRUD-007 | Integration | PATCH /api/v1/staff/9999 | Update nonexistent staff returns 404 | 404 Error | test_update_nonexistent_staff_returns_404 |
| CRUD-008 | Integration | DELETE /api/v1/utility-readings/<id> | Secretary can delete meter reading | 204 Success | test_secretary_can_delete_meter_reading |
| CRUD-009 | Integration | DELETE /api/v1/utility-readings/9999 | Delete nonexistent meter reading returns 404 | 404 Error | test_delete_nonexistent_meter_reading_returns_404 |
| CRUD-010 | Integration | PATCH /api/v1/work-items/<id> | Secretary can edit work item details | 200 Success | test_secretary_can_edit_work_item_details |
| CRUD-011 | Integration | PATCH /api/v1/work-items/<id> | Edit work item with unknown vendor returns 400 | 400 Error | test_edit_work_item_with_unknown_vendor_returns_400 |
| CRUD-012 | Integration | DELETE /api/v1/work-items/<id> | Secretary can delete work item | 204 Success | test_secretary_can_delete_work_item |
| CRUD-013 | Integration | DELETE /api/v1/work-items/<id> | Committee cannot edit or delete work items | 403 Error | test_committee_cannot_edit_or_delete_work_items |
| CRUD-014 | Integration | PATCH /api/v1/announcements/<id> | Secretary can edit announcement | 200 Success | test_secretary_can_edit_announcement |
| CRUD-015 | Integration | DELETE /api/v1/announcements/<id> | Secretary can delete announcement | 204 Success | test_secretary_can_delete_announcement |
| CRUD-016 | Integration | DELETE /api/v1/announcements/<id> | Resident cannot edit or delete announcements | 403 Error | test_resident_cannot_edit_or_delete_announcements |
| CRUD-017 | Integration | PATCH /api/v1/polls/<id> | Secretary can close poll early | 200 Success | test_secretary_can_close_poll_early |
| CRUD-018 | Integration | DELETE /api/v1/polls/<id> | Committee can delete poll | 204 Success | test_committee_can_delete_poll |
| CRUD-019 | Integration | DELETE /api/v1/polls/<id> | Deleting poll with votes cascades cleanly | 204 Success | test_deleting_poll_with_votes_cascades_cleanly |
| CRUD-020 | Integration | DELETE /api/v1/polls/<id> | Resident cannot edit or delete polls | 403 Error | test_resident_cannot_edit_or_delete_polls |
| CRUD-021 | Integration | PATCH /api/v1/documents/<id> | Secretary can rename and recategorize document | 200 Success | test_secretary_can_rename_and_recategorize_document |
| CRUD-022 | Integration | GET /api/v1/documents/<id>/download | Secretary can delete document | 404 Error | test_secretary_can_delete_document |
| CRUD-023 | Integration | DELETE /api/v1/documents/<id> | Resident cannot edit or delete documents | 403 Error | test_resident_cannot_edit_or_delete_documents |
| VND-001 | Integration | POST /api/v1/vendors | Secretary can create vendor | 201 Success | test_secretary_can_create_vendor |
| VND-002 | Integration | POST /api/v1/vendors | Duplicate vendor name returns 409 | 409 Error | test_duplicate_vendor_name_returns_409 |
| VND-003 | Integration | PATCH /api/v1/vendors/<id> | Secretary can list and update vendor | Success / Assertions pass | test_secretary_can_list_and_update_vendor |
| VND-004 | Integration | DELETE /api/v1/vendors/<id> | Secretary can delete unused vendor | 204 Success | test_secretary_can_delete_unused_vendor |
| VND-005 | Integration | DELETE /api/v1/vendors/1 | Cannot delete vendor in use | 409 Error | test_cannot_delete_vendor_in_use |
| VND-006 | Integration | POST /api/v1/vendors | Resident cannot manage vendors | 403 Error | test_resident_cannot_manage_vendors |
| VND-007 | Integration | GET /api/v1/meta/expense-categories | Secretary can create expense category | 201 Success | test_secretary_can_create_expense_category |
| VND-008 | Integration | POST /api/v1/meta/expense-categories | Duplicate expense category returns 409 | 409 Error | test_duplicate_expense_category_returns_409 |
| VND-009 | Integration | POST /api/v1/meta/complaint-categories | Secretary can create complaint category | 201 Success | test_secretary_can_create_complaint_category |
| VND-010 | Integration | POST /api/v1/meta/expense-categories | Resident cannot create categories | 403 Error | test_resident_cannot_create_categories |
| VND-011 | Integration | GET /api/v1/bills | Treasurer can list all bills | 200 Success | test_treasurer_can_list_all_bills |
| VND-012 | Integration | GET /api/v1/bills | Resident cannot list all bills | 403 Error | test_resident_cannot_list_all_bills |
| VND-013 | Integration | GET /api/v1/bills | Bills can be filtered by status | 200 Success | test_bills_can_be_filtered_by_status |
| VND-014 | Integration | POST /api/v1/bills/generate | Treasurer can generate this months bills | 201 Success | test_treasurer_can_generate_this_months_bills |
| VND-015 | Integration | POST /api/v1/bills/generate | Generating bills twice is idempotent | Success / Assertions pass | test_generating_bills_twice_is_idempotent |
| VND-016 | Integration | POST /api/v1/bills/generate | Resident cannot generate bills | 403 Error | test_resident_cannot_generate_bills |
| TASK-001 | Integration | POST /api/v1/users | Creating user sends welcome email | 201 Success | test_creating_user_sends_welcome_email |
| TASK-002 | Integration | POST /api/v1/complaints | Creating routed complaint notifies vendor | 201 Success | test_creating_routed_complaint_notifies_vendor |
| TASK-003 | Integration | POST /api/v1/announcements | Creating announcement notifies all residents | 201 Success | test_creating_announcement_notifies_all_residents |
| TASK-004 | Integration | GET /api/v1/finance/dashboard | Finance dashboard populates cache | 200 Success | test_finance_dashboard_populates_cache |
| TASK-005 | Integration | POST /api/v1/expenses | Creating expense invalidates dashboard cache | Success / Assertions pass | test_creating_expense_invalidates_dashboard_cache |
| TASK-006 | Integration | POST /api/v1/bills/<id>/pay | Paying a bill invalidates dashboard cache | Success / Assertions pass | test_paying_a_bill_invalidates_dashboard_cache |
| TASK-007 | Integration | POST /api/v1/ai/chat | Ai chat rate limit blocks after threshold | 429 Error | test_ai_chat_rate_limit_blocks_after_threshold |
| TASK-008 | Integration | POST /api/v1/ai/chat | Ai chat rate limit is per user | 503 Error | test_ai_chat_rate_limit_is_per_user |
| TASK-009 | Integration | Celery Task / Background | Generate monthly bills creates one per resident | Success / Assertions pass | test_generate_monthly_bills_creates_one_per_resident |
| TASK-010 | Integration | Celery Task / Background | Generate monthly bills is idempotent | Success / Assertions pass | test_generate_monthly_bills_is_idempotent |
| TASK-011 | Integration | Celery Task / Background | Expire stale visitor passes marks old awaiting passes | Success / Assertions pass | test_expire_stale_visitor_passes_marks_old_awaiting_passes |
| TASK-012 | Integration | POST /api/v1/visitor-passes | Expire stale visitor passes leaves recent passes alone | Success / Assertions pass | test_expire_stale_visitor_passes_leaves_recent_passes_alone |
| META-001 | Integration | GET /api/v1/meta/expense-categories | Expense categories lookup | 200 Success | test_expense_categories_lookup |
| META-002 | Integration | GET /api/v1/meta/complaint-categories | Complaint categories lookup | 200 Success | test_complaint_categories_lookup |
| META-003 | Integration | GET /api/v1/meta/expense-categories | Meta endpoints require authentication | 401 Error | test_meta_endpoints_require_authentication |

## Summary
| Metric | Value |
|---|---|
| Total automated test cases | 199 |
| Passed | 199 |
| Failed | 0 |
| Statement coverage (app/) | ~94% |
| Test files | 13 |
| Endpoints covered | ~50 |
