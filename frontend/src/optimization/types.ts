export interface Configuration {
  file: File;
  selectionId: number;
  riskLevel: string;
  maxWeight: string;
}

export interface Allocation {
  assetId: string;
  weight: number;
}

export interface OptimizationResult {
  allocations: (Allocation & { weightText: string })[];
  responseText: string;
  configuration: Omit<Configuration, 'file'> & {
    fileName: string;
    fileSize: number;
  };
}

export type FailureKind =
  'validation' | 'optimization' | 'network' | 'unavailable' | 'invalidResponse';

export class OptimizationError extends Error {
  constructor(
    readonly kind: FailureKind,
    message: string,
  ) {
    super(message);
  }
}
