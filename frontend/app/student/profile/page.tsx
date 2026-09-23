"use client";

import { useEffect, useState } from "react";
import { useRequireAuth } from "@/lib/useRequireAuth";
import { enrollmentsApi } from "@/lib/api";
import type { Enrollment } from "@/lib/types";
import Spinner from "@/components/Spinner";
import ProfileForm from "@/components/ProfileForm";
import ProfileHeader from "@/components/ProfileHeader";
import StatCard from "@/components/StatCard";

export default function StudentProfilePage() {
  const { user, loading } = useRequireAuth(["student"]);
  const [enrollments, setEnrollments] = useState<Enrollment[]>([]);
  const [statsLoading, setStatsLoading] = useState(true);

  useEffect(() => {
    if (!user) return;
    enrollmentsApi
      .mine()
      .then(setEnrollments)
      .catch(() => setEnrollments([]))
      .finally(() => setStatsLoading(false));
  }, [user]);

  if (loading || !user) return <Spinner />;

  const completed = enrollments.filter((e) => e.progress >= 100).length;
  const inProgress = enrollments.length - completed;

  return (
    <div className="animate-fade-in">
      <ProfileHeader user={user} />

      {!statsLoading && (
        <div className="mb-6 grid grid-cols-1 gap-4 sm:grid-cols-3">
          <StatCard label="Enrolled Courses" value={enrollments.length} />
          <StatCard label="In Progress" value={inProgress} />
          <StatCard label="Completed" value={completed} />
        </div>
      )}

      <h2 className="mb-3 text-lg font-semibold text-ink">Account settings</h2>
      <ProfileForm />
    </div>
  );
}
