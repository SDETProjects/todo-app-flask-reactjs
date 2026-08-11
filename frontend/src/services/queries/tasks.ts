import { useQuery } from "@tanstack/react-query";
import { getArchivedTasksOnUserAPI, getTasksOnUserAPI, TasksQueryParams } from "../api/tasks";

export const useGetTasksOnUserQuery = (params?: TasksQueryParams) => {
  return useQuery({
    queryKey: ["tasks", params],
    queryFn: () => getTasksOnUserAPI(params),
  });
};

export const useGetArchivedTasksOnUserQuery = () => {
  return useQuery({
    queryKey: ["archivedTasks"],
    queryFn: getArchivedTasksOnUserAPI,
  });
};
