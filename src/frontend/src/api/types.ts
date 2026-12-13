export type Role = 'admin' | 'student';
export type AccountStatus = 'pending' | 'approved' | 'cancelled' | 'deleted';

export interface User {
  id: number;
  email: string;
  role: Role;
  status: AccountStatus;
  full_name?: string | null;
  created_at: string;
  updated_at: string;
  last_login_at?: string | null;
  deleted_at?: string | null;
}

export interface SessionResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface SetupStatus {
  completed: boolean;
}

export interface Profile {
  user_id: number;
  full_name: string;
  education_level: string;
  subjects: string[];
  updated_at: string;
}

export interface StatusHistoryEntry {
  id: number;
  previous_status: AccountStatus;
  new_status: AccountStatus;
  changed_at: string;
}

export interface Account {
  id: number;
  email: string;
  full_name?: string | null;
  role: Role;
  status: AccountStatus;
  education_level?: string | null;
  subjects: string[];
  created_at: string;
  updated_at: string;
  deleted_at?: string | null;
  status_history: StatusHistoryEntry[];
}

export interface SpaceItem {
  id: number;
  title: string;
  created_at: string;
}

export interface StudySpace {
  id: number;
  user_id: number;
  created_at: string;
  items: SpaceItem[];
}

export interface Subject {
  id: number;
  owner_user_id: number;
  name: string;
  created_at: string;
  updated_at: string;
}

export interface Note {
  id: number;
  subject_id: number;
  owner_user_id: number;
  title: string;
  content: string;
  note_date: string;
  created_at: string;
  updated_at: string;
}

export interface NoteListResponse {
  items: Note[];
  total: number;
  message?: string | null;
}

export interface SubjectNotesCount {
  count: number;
  warning?: string | null;
}
