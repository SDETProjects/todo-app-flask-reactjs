import { useState } from "react";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { TasksQueryParams } from "@/services/api/tasks";
import { X } from "lucide-react";

interface IProps {
  onFilterChange: (params: TasksQueryParams) => void;
}

export const OrganizationToolbar = ({ onFilterChange }: IProps) => {
  const [searchQuery, setSearchQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [tagIdFilter, setTagIdFilter] = useState("");
  const [dueFilter, setDueFilter] = useState("");
  const [sortBy, setSortBy] = useState("created_at");
  const [sortDir, setSortDir] = useState("desc");

  const handleSearch = (value: string) => {
    setSearchQuery(value);
    updateFilters({ q: value || undefined });
  };

  const handleStatusChange = (value: string) => {
    setStatusFilter(value);
    updateFilters({ status: value || undefined });
  };

  const handleTagIdChange = (value: string) => {
    setTagIdFilter(value);
    updateFilters({ tagId: value ? parseInt(value) : undefined });
  };

  const handleDueChange = (value: string) => {
    setDueFilter(value);
    updateFilters({ due: value || undefined });
  };

  const handleSortByChange = (value: string) => {
    setSortBy(value);
    updateFilters({ sortBy: value });
  };

  const handleSortDirChange = (value: string) => {
    setSortDir(value);
    updateFilters({ sortDir: value });
  };

  const updateFilters = (changes: Partial<TasksQueryParams>) => {
    const params: TasksQueryParams = {
      q: searchQuery || undefined,
      status: statusFilter || undefined,
      tagId: tagIdFilter ? parseInt(tagIdFilter) : undefined,
      due: dueFilter || undefined,
      sortBy,
      sortDir,
      ...changes,
    };

    Object.keys(params).forEach((key) => {
      if (params[key as keyof TasksQueryParams] === undefined) {
        delete params[key as keyof TasksQueryParams];
      }
    });

    onFilterChange(params);
  };

  const handleClear = () => {
    setSearchQuery("");
    setStatusFilter("");
    setTagIdFilter("");
    setDueFilter("");
    setSortBy("created_at");
    setSortDir("desc");
    onFilterChange({ sortBy: "created_at", sortDir: "desc" });
  };

  const hasFilters = searchQuery || statusFilter || tagIdFilter || dueFilter;

  return (
    <div className="mb-6 space-y-4">
      <div className="flex gap-2">
        <Input
          placeholder="Search tasks..."
          value={searchQuery}
          onChange={(e) => handleSearch(e.target.value)}
          className="max-w-xs"
        />
        <Select value={statusFilter} onValueChange={handleStatusChange}>
          <SelectTrigger className="w-32">
            <SelectValue placeholder="Status" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="PENDING">Pending</SelectItem>
            <SelectItem value="IN_PROGRESS">In Progress</SelectItem>
            <SelectItem value="COMPLETED">Completed</SelectItem>
          </SelectContent>
        </Select>
        <Select value={dueFilter} onValueChange={handleDueChange}>
          <SelectTrigger className="w-32">
            <SelectValue placeholder="Due" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="today">Today</SelectItem>
            <SelectItem value="overdue">Overdue</SelectItem>
            <SelectItem value="none">No due date</SelectItem>
          </SelectContent>
        </Select>
        {hasFilters && (
          <Button
            variant="ghost"
            size="sm"
            onClick={handleClear}
            className="h-10"
          >
            <X className="w-4 h-4" />
          </Button>
        )}
      </div>

      <div className="flex gap-2">
        <Select value={sortBy} onValueChange={handleSortByChange}>
          <SelectTrigger className="w-40">
            <SelectValue placeholder="Sort by" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="created_at">Created At</SelectItem>
            <SelectItem value="due_date">Due Date</SelectItem>
            <SelectItem value="priority">Priority</SelectItem>
          </SelectContent>
        </Select>
        <Select value={sortDir} onValueChange={handleSortDirChange}>
          <SelectTrigger className="w-32">
            <SelectValue placeholder="Direction" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="asc">Ascending</SelectItem>
            <SelectItem value="desc">Descending</SelectItem>
          </SelectContent>
        </Select>
      </div>
    </div>
  );
};
