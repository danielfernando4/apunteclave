import { apiRequest } from '@/api/client';

const BASE = '/generaci_n_de_material_de_repaso_con_ia';

export type MaterialKind = 'guia' | 'conceptos' | 'cuestionario' | 'tarjetas';
export type MaterialStatus = 'en_revision' | 'guardado';

export interface GuideSection {
  heading?: string;
  title?: string;
  body?: string;
  content?: string;
}

export interface ConceptItem {
  term?: string;
  definition?: string;
}

export interface QuestionItem {
  question?: string;
  prompt?: string;
  options?: string[];
}

export interface CardItem {
  front?: string;
  back?: string;
}

export interface MaterialPayload {
  title?: string;
  intro?: string;
  summary?: string;
  sections?: GuideSection[];
  concepts?: ConceptItem[];
  questions?: QuestionItem[];
  cards?: CardItem[];
  [key: string]: unknown;
}

export interface Material {
  id: number;
  owner_user_id: number;
  subject_id: number;
  kind: MaterialKind;
  status: MaterialStatus;
  payload: MaterialPayload;
  source_note_ids: number[];
  created_at: string;
  updated_at: string;
  saved_at: string | null;
}

export interface AvailableNote {
  id: number;
  subject_id: number;
  title: string;
  content_length: number;
}

export interface AnswerInput {
  question_index: number;
  answer_text: string;
}

export interface AnswerRecord extends AnswerInput {
  id: number;
  material_id: number;
  created_at: string;
}

export interface SaveReviewedPayload {
  material_id: number;
  subject_id?: number | null;
  source_note_ids?: number[] | null;
}

export interface GenerationError {
  detail?: string;
  status?: number;
}

export function listAvailableNotes(): Promise<AvailableNote[]> {
  return apiRequest<AvailableNote[]>(`${BASE}/apuntes-disponibles`);
}

export function generateMaterial(
  kind: MaterialKind,
  noteIds: number[],
): Promise<Material> {
  return apiRequest<Material>(`${BASE}/generar`, {
    method: 'POST',
    body: JSON.stringify({ note_ids: noteIds, kind }),
  });
}

export function generateCards(noteIds: number[]): Promise<Material> {
  return apiRequest<Material>(`${BASE}/tarjetas`, {
    method: 'POST',
    body: JSON.stringify({ note_ids: noteIds }),
  });
}

export function listCards(): Promise<Material[]> {
  return apiRequest<Material[]>(`${BASE}/tarjetas`);
}

export function listMaterials(): Promise<Material[]> {
  return apiRequest<Material[]>(`${BASE}/materiales`);
}

export function getMaterialById(materialId: number): Promise<Material> {
  return apiRequest<Material>(`${BASE}/materiales/${materialId}`);
}

export function getMaterial(materialId: number): Promise<Material> {
  return apiRequest<Material>(`${BASE}/material/${materialId}`);
}

export function saveMaterial(materialId: number): Promise<Material> {
  return apiRequest<Material>(`${BASE}/material/${materialId}/guardar`, {
    method: 'POST',
  });
}

export function saveReviewedMaterial(
  payload: SaveReviewedPayload,
): Promise<Material> {
  return apiRequest<Material>(`${BASE}/materiales`, {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function listSavedMaterials(): Promise<Material[]> {
  return apiRequest<Material[]>(`${BASE}/material`);
}

export function deleteMaterial(materialId: number): Promise<void> {
  return apiRequest<void>(`${BASE}/material/${materialId}`, { method: 'DELETE' });
}

export function deleteMaterialById(materialId: number): Promise<void> {
  return apiRequest<void>(`${BASE}/materiales/${materialId}`, {
    method: 'DELETE',
  });
}

export function submitAnswers(
  materialId: number,
  answers: AnswerInput[],
): Promise<AnswerRecord[]> {
  return apiRequest<AnswerRecord[]>(`${BASE}/materiales/${materialId}/respuestas`, {
    method: 'POST',
    body: JSON.stringify(answers),
  });
}
