import { Node, ReferenceReceiver } from '@motion-canvas/2d';

declare module '@motion-canvas/2d/lib/components/types' {
  interface JSXProps {
    ref?: ReferenceReceiver<Node>;
    key?: string;
  }
}

declare module '@motion-canvas/2d/lib/jsx-runtime' {
  export function jsx(
    type: any,
    config: { ref?: ReferenceReceiver<any>; children?: any; [key: string]: any },
    key?: any
  ): any;

  export const Fragment: symbol;
}

declare global {
  namespace JSX {
    interface Element extends Node {}
    interface IntrinsicElements {
      [elemName: string]: {
        ref?: ReferenceReceiver<Node>;
        key?: string;
        children?: any;
        [key: string]: any;
      };
    }
  }
}