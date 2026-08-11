import { Priority } from "@/types/types";
import { Badge } from "@/components/ui/badge";

interface IProps {
  priority: Priority;
}

export const PriorityBadge = ({ priority }: IProps) => {
  const priorityMap: Record<Priority, { label: string; variant: any }> = {
    "TaskPriority.LOW": { label: "Low", variant: "outline" },
    "TaskPriority.MEDIUM": { label: "Medium", variant: "secondary" },
    "TaskPriority.HIGH": { label: "High", variant: "destructive" },
  };

  const { label, variant } = priorityMap[priority];

  return <Badge variant={variant}>{label}</Badge>;
};
