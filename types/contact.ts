export type Category = "Family" | "Friends" | "Work" | "Other";

export interface Phone {
  id: string;
  label: string;
  number: string;
}

export interface Email {
  id: string;
  label: string;
  address: string;
}

export interface Contact {
  id: string;
  fullName: string;
  phones: Phone[];
  emails: Email[];
  address: string;
  category: Category;
  avatarUrl?: string;
  groupIds?: string[];
  createdAt: string;
}

export interface Group {
  id: string;
  name: string;
}
