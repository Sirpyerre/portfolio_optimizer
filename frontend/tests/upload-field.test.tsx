import { fireEvent, render, screen } from '@testing-library/react';
import { expect, it, vi } from 'vitest';
import { UploadField } from '../src/components/UploadField';

it('accepts files through the selector and drop target and lets users remove them', () => {
  const onSelect = vi.fn();
  const file = new File(['Date,A,B'], 'example.csv');
  const replacement = new File(['Date,A,C'], 'replacement.csv');
  const view = render(<UploadField onSelect={onSelect} />);
  const input = screen.getByLabelText('Archivo de retornos');
  fireEvent.change(input, { target: { files: [file] } });
  expect(onSelect).toHaveBeenLastCalledWith(file);
  view.rerender(<UploadField file={file} onSelect={onSelect} />);
  expect(screen.getByText('example.csv')).toBeDefined();
  const target = input.parentElement as HTMLElement;
  fireEvent.dragOver(target);
  expect(target.classList.contains('is-dragging')).toBe(true);
  fireEvent.drop(target, { dataTransfer: { files: [replacement] } });
  expect(onSelect).toHaveBeenLastCalledWith(replacement);
  fireEvent.click(screen.getByRole('button', { name: 'Quitar archivo' }));
  expect(onSelect).toHaveBeenLastCalledWith();
  expect(document.activeElement).toBe(input);
});
