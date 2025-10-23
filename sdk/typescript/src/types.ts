export type Lang = 'en' | 'si' | 'ta';

export type Bloom = 'remember' | 'understand' | 'apply' | 'analyze' | 'evaluate' | 'create';

export type Difficulty = 'easy' | 'medium' | 'hard';

export type QuizType =
  | 'mcq'
  | 'tf'
  | 'hoq'
  | 'fiib'
  | 'fiib_drag'
  | 'match'
  | 'image_mcq'
  | 'diagram_q'
  | 'summary'
  | 'bloom';

export interface GenerateCounts {
  mcq?: number;
  tf?: number;
  hoq?: number;
  fiib?: number;
  fiib_drag?: number;
  match?: number;
  image_mcq?: number;
  diagram_q?: number;
  summary?: number;
  bloom_remember?: number;
  bloom_understand?: number;
  bloom_apply?: number;
  bloom_analyze?: number;
  bloom_evaluate?: number;
  bloom_create?: number;
}

export interface GenerateBatchRequest {
  org_id: number;
  pack_id?: number | null;
  chapter_id?: number | null;
  subject_id: number;
  grade: string;
  lang: Lang;
  difficulty: Difficulty;
  counts: GenerateCounts;
}

export interface ReviewItem {
  id: number;
  question: string;
  status: 'pending' | 'approved' | 'rejected';
  difficulty: Difficulty;
  type: QuizType;
  bloom?: Bloom | null;
}

export interface GenerateBatchResponse {
  created: Record<string, number>;
}

export interface HighVolumeResponse {
  accepted_counts: Record<string, number>;
  stream_id: string;
}
