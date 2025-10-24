import { z } from 'zod';

// This file defines Zod schemas for runtime validation and derives TypeScript types from them.
// These schemas ensure that data, especially from forms, matches the expected structure.

// Zod schema for validating a single email address object.
export const emailSchema = z.object({
  value: z.string().email("Invalid email format"),
  is_primary: z.boolean(),
});

// Zod schema for validating a contact object, including a list of emails.
export const contactSchema = z.object({
  first_name: z.string().min(1, "First name is required"),
  last_name: z.string().min(1, "Last name is required"),
  emails: z.array(emailSchema).min(1, "At least one email is required"),
});

// Zod schema for validating a lead object, which can optionally include a primary contact.
// This is primarily used for validating the lead creation form.
export const leadSchema = z.object({
  name: z.string().min(1, "Lead name is required"),
  domain: z.string().optional(),
  status: z.enum(['new', 'qualified', 'lost']),
  primary_contact: contactSchema.optional(),
});

// TypeScript type for a Lead object as it is received from the backend API.
// It's derived from the base leadSchema and extended with server-generated fields like `id` and `created_at`.
export type Lead = z.infer<typeof leadSchema> & { id: number; created_at: string; primary_contact: z.infer<typeof contactSchema> & { id: number, emails: (z.infer<typeof emailSchema> & {id: number, contact_id: number})[] } | null };
