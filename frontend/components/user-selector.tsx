"use client";

import { useEffect, useState } from "react";

import { fetchJson, type User } from "@/lib/api";

export function UserSelector({ value, onChange }: { value: number; onChange: (id: number) => void }) {
  const [users, setUsers] = useState<User[]>([]);

  useEffect(() => {
    fetchJson<User[]>("/api/users").then(setUsers).catch(() => setUsers([]));
  }, []);

  return (
    <select
      className="h-10 rounded-md border bg-white px-3 text-sm"
      value={value}
      onChange={(event) => onChange(Number(event.target.value))}
    >
      {users.map((user) => (
        <option key={user.id} value={user.id}>
          {user.name} - {user.persona}
        </option>
      ))}
    </select>
  );
}

