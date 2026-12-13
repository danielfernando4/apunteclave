import { apiRequest } from '@/api/client';
import type { Note, NoteListResponse, Subject, SubjectNotesCount } from '@/api/types';

const BASE = '/materias_y_apuntes_de_estudio';

export interface NotePayload {
  title: string;
  content: string;
  note_date: string;
}

export interface NoteSearchParams {
  q?: string;
  materia_id?: number;
}

export function listSubjects(): Promise<Subject[]> {
  return apiRequest<Subject[]>(`${BASE}/materias`);
}

export function getSubject(subjectId: number): Promise<Subject> {
  return apiRequest<Subject>(`${BASE}/materias/${subjectId}`);
}

export function createSubject(name: string): Promise<Subject> {
  return apiRequest<Subject>(`${BASE}/materias`, {
    method: 'POST',
    body: JSON.stringify({ name }),
  });
}

export function renameSubject(subjectId: number, name: string): Promise<Subject> {
  return apiRequest<Subject>(`${BASE}/materias/${subjectId}`, {
    method: 'PATCH',
    body: JSON.stringify({ name }),
  });
}

export function deleteSubject(subjectId: number): Promise<void> {
  return apiRequest<void>(`${BASE}/materias/${subjectId}`, { method: 'DELETE' });
}

export function countSubjectNotes(subjectId: number): Promise<SubjectNotesCount> {
  return apiRequest<SubjectNotesCount>(`${BASE}/materias/${subjectId}/apuntes/count`);
}

export function listNotes(subjectId: number): Promise<Note[]> {
  return apiRequest<Note[]>(`${BASE}/materias/${subjectId}/apuntes`);
}

export function createNote(subjectId: number, payload: NotePayload): Promise<Note> {
  return apiRequest<Note>(`${BASE}/materias/${subjectId}/apuntes`, {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function getNote(noteId: number): Promise<Note> {
  return apiRequest<Note>(`${BASE}/apuntes/${noteId}`);
}

export function updateNote(noteId: number, payload: NotePayload): Promise<Note> {
  return apiRequest<Note>(`${BASE}/apuntes/${noteId}`, {
    method: 'PUT',
    body: JSON.stringify(payload),
  });
}

export function deleteNote(noteId: number): Promise<void> {
  return apiRequest<void>(`${BASE}/apuntes/${noteId}`, { method: 'DELETE' });
}

export function searchNotes(params: NoteSearchParams = {}): Promise<NoteListResponse> {
  const search = new URLSearchParams();
  if (params.q && params.q.trim()) {
    search.set('q', params.q.trim());
  }
  if (typeof params.materia_id === 'number') {
    search.set('materia_id', String(params.materia_id));
  }
  const query = search.toString();
  return apiRequest<NoteListResponse>(`${BASE}/apuntes${query ? `?${query}` : ''}`);
}
