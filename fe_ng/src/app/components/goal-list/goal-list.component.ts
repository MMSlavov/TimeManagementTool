import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Goal } from '../../Goal';
import { GoalService } from '../../services/goal.service';

@Component({
  selector: 'app-goal-list',
  imports: [CommonModule],
  templateUrl: './goal-list.component.html',
  styleUrl: './goal-list.component.css'
})

export class GoalListComponent {
  goals: Goal[] = [];
  constructor(private goalService: GoalService) { }

  ngOnInit() {
    this.goalService.getGoals().subscribe((data: Goal[]) => {
      this.goals = data;
    });
  }
}
