import tseslint from 'typescript-eslint';

export default [{
  files: ['src/**/*.{ts,tsx}'],
  languageOptions: {parser: tseslint.parser},
  plugins: {'@typescript-eslint': tseslint.plugin},
  rules: {
    'no-debugger': 'error',
    'no-dupe-args': 'error',
    'no-dupe-keys': 'error',
    'no-unreachable': 'error',
    '@typescript-eslint/no-unused-vars': ['error', {args: 'none'}],
  },
}];
