import React, { useState, useEffect } from 'react';
import { useQuery, useMutation, useQueryClient, type UseMutationResult } from '@tanstack/react-query';
import axios from 'axios';
import { z } from 'zod';
import { leadSchema, type Lead } from './types';
import styles from './App.module.css';

// API base URL, dynamically set from environment variables, with a fallback for local development.
const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';

/**
 * Custom Debounce Hook
 * Delays the update of a value until a certain amount of time has passed without it changing.
 * This is useful for preventing excessive API calls, for example, in a search input.
 * @param value The value to debounce.
 * @param delay The debounce delay in milliseconds.
 * @returns The debounced value.
 */
function useDebounce<T>(value: T, delay: number): T {
  // State to store the debounced value
  const [debouncedValue, setDebouncedValue] = useState<T>(value);

  useEffect(() => {
    // Set up a timer to update the debounced value after the specified delay
    const handler = setTimeout(() => {
      setDebouncedValue(value);
    }, delay);

    // Cleanup function: clear the timer if the value changes before the delay has passed
    return () => {
      clearTimeout(handler);
    };
  }, [value, delay]); // Re-run the effect if the value or delay changes

  return debouncedValue;
}

// --- API Functions ---

/**
 * Fetches a list of leads from the backend API.
 * @param query The search query string.
 * @param status The lead status to filter by.
 * @returns A promise that resolves to an array of leads.
 */
const fetchLeads = async (query: string, status: string) => {
  const params = new URLSearchParams();
  if (query) params.append('q', query);
  if (status) params.append('status', status);
  params.append('limit', '100'); // Hardcoded limit for simplicity
  params.append('offset', '0');  // Hardcoded offset for simplicity

  const { data } = await axios.get(`${API_URL}/leads?${params.toString()}`);
  return data.items as Lead[];
};

/**
 * Updates the status of a specific lead.
 * @param leadId The ID of the lead to update.
 * @param status The new status for the lead.
 * @returns A promise that resolves to the updated lead data.
 */
const updateLeadStatus = async ({ leadId, status }: { leadId: number; status: string }) => {
  // The backend now expects a JSON object with a "status" key.
  const { data } = await axios.post(`${API_URL}/leads/${leadId}/status`, { status });
  return data;
};

/**
 * Creates a new lead by sending a POST request to the backend API.
 * @param lead The lead data, conforming to the Zod schema.
 * @returns A promise that resolves to the created lead data.
 */
const createLead = async (lead: z.infer<typeof leadSchema>) => {
  const { data } = await axios.post(`${API_URL}/leads`, lead);
  return data;
};

// --- Components ---

/**
 * A form component for creating a new lead.
 * Handles form state, validation, and submission.
 * @param mutation The react-query mutation object for creating a lead.
 */
const LeadForm = ({ mutation }: { mutation: UseMutationResult<any, Error, z.infer<typeof leadSchema>, unknown> }) => {
    // State for lead fields
    const [name, setName] = useState('');
    const [domain, setDomain] = useState('');
    
    // State for optional primary contact fields
    const [addContact, setAddContact] = useState(false);
    const [firstName, setFirstName] = useState('');
    const [lastName, setLastName] = useState('');
    
    // State for contact emails, each with a unique ID for React keys
    type EmailEntry = { value: string; is_primary: boolean; id: number };
    const [emails, setEmails] = useState<EmailEntry[]>([{ value: '', is_primary: true, id: Date.now() }]);
    
    // State for Zod validation errors
    const [errors, setErrors] = useState<z.ZodError | null>(null);

    // Handles changes to an email input field
    const handleEmailChange = (index: number, value: string) => {
        const newEmails = [...emails];
        newEmails[index].value = value;
        setEmails(newEmails);
    };

    // Handles changing which email is the primary one (using radio buttons)
    const handlePrimaryChange = (index: number) => {
        const newEmails = emails.map((email, i) => ({
            ...email,
            is_primary: i === index,
        }));
        setEmails(newEmails);
    };

    // Adds a new, empty email field to the form
    const addEmail = () => {
        const isAnyPrimary = emails.some(e => e.is_primary);
        // If no email is primary, make the new one primary by default
        setEmails([...emails, { value: '', is_primary: !isAnyPrimary, id: Date.now() }]);
    };

    // Removes an email field from the form
    const removeEmail = (index: number) => {
        const newEmails = emails.filter((_, i) => i !== index);
        // If the removed email was primary, make the first one in the list primary
        if (emails[index].is_primary && newEmails.length > 0) {
            newEmails[0].is_primary = true;
        }
        setEmails(newEmails);
    };

    // Handles form submission
    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        // Construct the lead data object based on form state
        const leadData: any = { name, domain, status: 'new' };
        if (addContact) {
            leadData.primary_contact = {
                first_name: firstName,
                last_name: lastName,
                // Filter out empty email fields before submission
                emails: emails.filter(e => e.value.trim() !== '').map(({ value, is_primary }) => ({ value, is_primary })),
            };
        }

        // Validate the data against the Zod schema
        const result = leadSchema.safeParse(leadData);
        if (!result.success) {
            // If validation fails, set the errors state to display them
            setErrors(result.error);
        } else {
            // If validation succeeds, clear errors and execute the mutation
            setErrors(null);
            mutation.mutate(result.data, {
                onSuccess: () => {
                    // On successful creation, reset the form fields
                    setName('');
                    setDomain('');
                    setAddContact(false);
                    setFirstName('');
                    setLastName('');
                    setEmails([{ value: '', is_primary: true, id: Date.now() }]);
                    setErrors(null);
                }
            });
        }
    };

    return (
        <form onSubmit={handleSubmit} className={styles.form}>
            <h3 className={styles.h3}>Create New Lead</h3>
            <input type="text" value={name} onChange={e => setName(e.target.value)} placeholder="Lead Name" className={styles.input} />
            <input type="text" value={domain} onChange={e => setDomain(e.target.value)} placeholder="Domain" className={styles.input} />
            
            <div>
                <label>
                    <input type="checkbox" checked={addContact} onChange={e => setAddContact(e.target.checked)} />
                    Add Primary Contact
                </label>
            </div>

            {addContact && (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', borderTop: '1px solid #eee', paddingTop: '1rem' }}>
                    <input type="text" value={firstName} onChange={e => setFirstName(e.target.value)} placeholder="First Name" className={styles.input} />
                    <input type="text" value={lastName} onChange={e => setLastName(e.target.value)} placeholder="Last Name" className={styles.input} />
                    
                    {emails.map((email, index) => (
                        <div key={email.id} style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                            <input
                                type="email"
                                value={email.value}
                                onChange={(e) => handleEmailChange(index, e.target.value)}
                                placeholder="Email"
                                className={styles.input}
                                style={{ flex: 1 }}
                            />
                            <label>
                                <input
                                    type="radio"
                                    name="primary_email"
                                    checked={email.is_primary}
                                    onChange={() => handlePrimaryChange(index)}
                                />
                                Primary
                            </label>
                            {emails.length > 1 && (
                                <button type="button" onClick={() => removeEmail(index)} style={{padding: '0.2rem 0.4rem', border: '1px solid #ccc', background: '#eee', cursor: 'pointer'}}>X</button>
                            )}
                        </div>
                    ))}
                    <button type="button" onClick={addEmail} style={{alignSelf: 'flex-start', padding: '0.5rem', border: '1px solid #ccc'}}>Add Email</button>
                </div>
            )}
            
            <button type="submit" disabled={mutation.isPending} className={styles.button}>
                {mutation.isPending ? 'Creating...' : 'Create Lead'}
            </button>
            {errors && <div className={styles.error}>{errors.errors.map(e => <div key={e.path.join('.')}>{e.path.join('.')}: {e.message}</div>)}</div>}
            {mutation.isError && <div className={styles.error}>An error occurred: {String(mutation.error)}</div>}
        </form>
    );
}

/**
 * A component to display a list of leads in a table.
 * Handles loading, error, and empty states.
 */
const LeadList = ({ leads, isLoading, error, updateStatusMutation }: {
    leads: Lead[] | undefined,
    isLoading: boolean,
    error: Error | null,
    updateStatusMutation: UseMutationResult<Lead, Error, { leadId: number; status: string; }, unknown>
}) => {
    // Display loading message while data is being fetched
    if (isLoading) return <div>Loading...</div>;
    // Display error message if fetching fails
    if (error) return <div>Error fetching leads. Is the backend running? Details: {error.message}</div>;
    // Display message if no leads are found
    if (!leads || leads.length === 0) return <div>No leads found.</div>;

    return (
        <table className={styles.table}>
            <thead>
                <tr>
                    <th className={styles.th}>Name</th>
                    <th className={styles.th}>Domain</th>
                    <th className={styles.th}>Status</th>
                    <th className={styles.th}>Primary Contact</th>
                    <th className={styles.th}>Created At</th>
                </tr>
            </thead>
            <tbody>
                {leads.map(lead => (
                    <tr key={lead.id}>
                        <td className={styles.td}>{lead.name}</td>
                        <td className={styles.td}>{lead.domain}</td>
                        <td className={styles.td}>
                            <select
                                value={lead.status}
                                onChange={(e) => updateStatusMutation.mutate({ leadId: lead.id, status: e.target.value })}
                                className={styles.input} // Re-use existing style for consistency
                            >
                                <option value="new">New</option>
                                <option value="qualified">Qualified</option>
                                <option value="lost">Lost</option>
                            </select>
                        </td>
                        <td className={styles.td}>{lead.primary_contact ? `${lead.primary_contact.first_name} ${lead.primary_contact.last_name}` : 'N/A'}</td>
                        <td className={styles.td}>{new Date(lead.created_at).toLocaleDateString()}</td>
                    </tr>
                ))}
            </tbody>
        </table>
    );
}

/**
 * The main application component.
 * Manages the overall state, data fetching, and renders the main layout.
 */
function App() {
  // State for search and filter inputs
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  // Debounce the search term to avoid excessive API calls while typing
  const debouncedSearchTerm = useDebounce(searchTerm, 500); // 500ms delay
  const queryClient = useQueryClient();

  // React Query hook for fetching leads data.
  // It automatically re-fetches when the queryKey (debouncedSearchTerm or statusFilter) changes.
  const { data: leads, isLoading, error } = useQuery<Lead[], Error>({
    queryKey: ['leads', debouncedSearchTerm, statusFilter],
    queryFn: () => fetchLeads(debouncedSearchTerm, statusFilter),
  });

  // React Query hook for the "create lead" mutation.
  const mutation = useMutation({
    mutationFn: createLead,
    onSuccess: () => {
      // After a successful mutation, invalidate the 'leads' query to trigger a re-fetch.
      queryClient.invalidateQueries({ queryKey: ['leads'] });
    },
  });

  // React Query hook for the "update lead status" mutation.
  const updateStatusMutation = useMutation({
    mutationFn: updateLeadStatus,
    onSuccess: () => {
      // After a successful mutation, invalidate the 'leads' query to trigger a re-fetch.
      queryClient.invalidateQueries({ queryKey: ['leads'] });
    },
  });

  return (
    <div>
      <h1 className={styles.h1}>Lead Mini-CRM</h1>
      <div className={styles.container}>
        <div className={styles.formContainer}>
            <LeadForm mutation={mutation} />
        </div>
        <div className={styles.listContainer}>
            <div className={styles.filters}>
                <input
                  type="text"
                  placeholder="Search by name or domain..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className={styles.input}
                  style={{flex: 1}}
                />
                <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)} className={styles.input}>
                  <option value="">All Statuses</option>
                  <option value="new">New</option>
                  <option value="qualified">Qualified</option>
                  <option value="lost">Lost</option>
                </select>
            </div>
            <LeadList leads={leads} isLoading={isLoading} error={error} updateStatusMutation={updateStatusMutation} />
        </div>
      </div>
    </div>
  )
}

export default App;
