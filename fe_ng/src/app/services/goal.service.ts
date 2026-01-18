import { Injectable } from '@angular/core';
import { Goal } from '../Goal';
import { HttpClient } from '@angular/common/http';

@Injectable({
  providedIn: 'root'
})
export class GoalService {
  constructor(private http: HttpClient) { }

  baseUrl = 'http://localhost:8000/api/goals';

  getGoals() {
    return this.http.get<Goal[]>(this.baseUrl);
  }
}
