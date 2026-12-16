export type BeneficiaryStatus =
  | "PENDING"
  | "ACTIVE"
  | "REJECTED"
  | "INACTIVE";


export interface Beneficiary {
  id: number;
  source_account_id: number;
  source_account_number: string;
  destination_account_number: string;
  beneficiary_name: string;
  nickname: string | null;
  status: BeneficiaryStatus;
  created_by: string;
  reviewed_by: string | null;
  review_remarks: string | null;
  created_at: string;
  reviewed_at: string | null;
  updated_at: string | null;
  can_approve: boolean;
  can_reject: boolean;
  can_deactivate: boolean;
}


export interface BeneficiaryFilters {
  search?: string;
  source_account_id?: number;
  status?: BeneficiaryStatus;
  page: number;
  page_size: number;
}


export interface BeneficiaryListResponse {
  items: Beneficiary[];
  total_records: number;
  page: number;
  page_size: number;
  total_pages: number;
}


export interface BeneficiarySummary {
  total_beneficiaries: number;
  active_beneficiaries: number;
  pending_beneficiaries: number;
  rejected_beneficiaries: number;
  inactive_beneficiaries: number;
}


export interface BeneficiaryCreateRequest {
  source_account_id: number;
  destination_account_number: string;
  nickname?: string;
}


export interface BeneficiaryAction {
  id: number;
  action: string;
  performed_by: string;
  previous_status: string | null;
  new_status: string;
  remarks: string | null;
  created_at: string;
}


export type BeneficiaryOperation =
  | "approve"
  | "reject"
  | "deactivate";