// themes.ts
// MIT License
// Copyright (c) 2026 Pichai takengrach (pichaitoot@gmail.com / tootack__@outlook.com)
//
// Permission is hereby granted, free of charge, to any person obtaining a copy...
export type ThemeMode = "light" | "dark" | "custom";

export interface SyntaxColors {
  background: string;
  foreground: string;
  keyword: string;
  function: string;
  variable: string;
  number: string;
  string: string;
  comment: string;
}

export interface DiffColors {
  added: string;
  removed: string;
  context: string;
}

export interface Theme {
  id: string;
  name: string;
  mode: ThemeMode;
  syntax: SyntaxColors;
  diff: DiffColors;
  border: string;
  accent: string;
}

export const THEMES: Theme[] = [
  {
    id: "google-light",
    name: "Google Code Light",
    mode: "light",
    border: "#9aa4b2",
    accent: "#00c853",
    syntax: {
      background: "#ffffff",
      foreground: "#202124",
      keyword: "#1a73e8",
      function: "#9334e6",
      variable: "#202124",
      number: "#188038",
      string: "#d93025",
      comment: "#5f6368",
    },
    diff: {
      added: "#188038",
      removed: "#d93025",
      context: "#5f6368",
    },
  },
  {
    id: "dracula-dark",
    name: "Dracula Dark",
    mode: "dark",
    border: "#44475a",
    accent: "#50fa7b",
    syntax: {
      background: "#282a36",
      foreground: "#f8f8f2",
      keyword: "#ff79c6",
      function: "#8be9fd",
      variable: "#f8f8f2",
      number: "#bd93f9",
      string: "#f1fa8c",
      comment: "#6272a4",
