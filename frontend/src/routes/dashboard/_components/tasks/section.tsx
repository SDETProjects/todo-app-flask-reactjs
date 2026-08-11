import { useState } from "react";
import { useGetTasksOnUserQuery } from "@/services/queries/tasks";
import { EmptyState } from "./empty-state";
import { CreateDialog } from "./create-dialog";
import { TaskCard } from "./card";
import { OrganizationToolbar } from "./organization-toolbar";
import { TasksQueryParams } from "@/services/api/tasks";
import { Task } from "@/types/types";

export const TasksSection = () => {
  const [queryParams, setQueryParams] = useState<TasksQueryParams>({
    sortBy: "created_at",
    sortDir: "desc",
  });

  const { data: tasks = [] } = useGetTasksOnUserQuery(queryParams);

  return (
    <div>
      <div className="flex justify-center mb-4 md:mb-6 lg:mb-8">
        <CreateDialog />
      </div>
      <OrganizationToolbar onFilterChange={setQueryParams} />
      {tasks.length === 0 ? (
        <EmptyState />
      ) : (
        <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
          {tasks.map((task) => (
            <TaskCard key={task.id} task={task} />
          ))}
        </div>
      )}
    </div>
  );
};
