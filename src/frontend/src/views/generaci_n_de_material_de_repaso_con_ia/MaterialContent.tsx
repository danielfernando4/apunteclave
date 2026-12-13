import { BookOpen, Brain, Lightbulb, ListChecks } from 'lucide-react';

import type { MaterialPayload } from './moduleApi';

export function MaterialContent({ payload }: { payload: MaterialPayload }) {
  const sections = payload.sections ?? [];
  const concepts = payload.concepts ?? [];
  const questions = payload.questions ?? [];
  const cards = payload.cards ?? [];

  return (
    <div className="space-y-5 text-sm text-slate-700">
      {payload.title ? (
        <h3 className="text-base font-semibold text-slate-900">{payload.title}</h3>
      ) : null}
      {payload.intro ? <p className="text-slate-600">{payload.intro}</p> : null}

      {sections.length > 0 ? (
        <div className="space-y-3">
          <h4 className="flex items-center gap-2 text-sm font-semibold uppercase tracking-wide text-indigo-700">
            <BookOpen className="h-4 w-4" aria-hidden="true" />
            Secciones de la guía
          </h4>
          {sections.map((section, index) => (
            <div
              key={index}
              className="rounded-xl border border-slate-200 bg-slate-50 px-4 py-3"
            >
              <p className="font-semibold text-slate-900">
                {section.heading ?? section.title ?? `Sección ${index + 1}`}
              </p>
              <p className="mt-1 whitespace-pre-line text-slate-600">
                {section.body ?? section.content ?? ''}
              </p>
            </div>
          ))}
        </div>
      ) : null}

      {concepts.length > 0 ? (
        <div className="space-y-2">
          <h4 className="flex items-center gap-2 text-sm font-semibold uppercase tracking-wide text-indigo-700">
            <Lightbulb className="h-4 w-4" aria-hidden="true" />
            Conceptos clave
          </h4>
          <ul className="space-y-2">
            {concepts.map((concept, index) => (
              <li
                key={index}
                className="rounded-xl border border-amber-200 bg-amber-50 px-4 py-3"
              >
                <p className="font-semibold text-amber-900">{concept.term}</p>
                <p className="mt-1 text-amber-800">{concept.definition}</p>
              </li>
            ))}
          </ul>
        </div>
      ) : null}

      {questions.length > 0 ? (
        <div className="space-y-2">
          <h4 className="flex items-center gap-2 text-sm font-semibold uppercase tracking-wide text-indigo-700">
            <ListChecks className="h-4 w-4" aria-hidden="true" />
            Preguntas
          </h4>
          <ol className="list-decimal space-y-2 pl-5">
            {questions.map((question, index) => (
              <li key={index} className="text-slate-700">
                <p className="font-medium">
                  {question.question ?? question.prompt ?? `Pregunta ${index + 1}`}
                </p>
                {question.options && question.options.length > 0 ? (
                  <ul className="mt-1 list-disc pl-5 text-slate-500">
                    {question.options.map((option, optionIndex) => (
                      <li key={optionIndex}>{option}</li>
                    ))}
                  </ul>
                ) : null}
              </li>
            ))}
          </ol>
        </div>
      ) : null}

      {cards.length > 0 ? (
        <div className="space-y-2">
          <h4 className="flex items-center gap-2 text-sm font-semibold uppercase tracking-wide text-indigo-700">
            <Brain className="h-4 w-4" aria-hidden="true" />
            Tarjetas de repaso
          </h4>
          <div className="grid gap-3 sm:grid-cols-2">
            {cards.map((card, index) => (
              <div
                key={index}
                className="rounded-xl border border-indigo-200 bg-indigo-50 px-4 py-3"
              >
                <p className="text-xs font-semibold uppercase tracking-wide text-indigo-500">
                  Frente
                </p>
                <p className="font-medium text-indigo-900">{card.front}</p>
                <p className="mt-2 text-xs font-semibold uppercase tracking-wide text-indigo-500">
                  Reverso
                </p>
                <p className="text-indigo-800">{card.back}</p>
              </div>
            ))}
          </div>
        </div>
      ) : null}
    </div>
  );
}
