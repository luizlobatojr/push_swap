/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   stack.c                                            :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/09 11:55:59 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/09 12:08:30 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

int	stack_init(t_stack *s, int cap_elems)
{
	if (!s || cap_elems < 0)
		return (0);
	s->cap = cap_elems + 1;
	s->head = 0;
	s->size = 0;
	s->data = malloc(sizeof(int) * (size_t)s->cap);
	if (!s->data)
	{
		s->cap = 0;
		return (0);
	}
	return (1);
}

void	stack_free(t_stack *s)
{
	if (!s)
		return ;
	if (s->data)
		free(s->data);
	s->data = NULL;
	s->cap = 0;
	s->head = 0;
	s->size = 0;
}

int	stack_at(const t_stack *s, int idx)
{
	int	pos;

	if (!s || !s->data || idx < 0 || idx >= s->size)
		return (0);
	pos = (s->head + idx) % s->cap;
	return (s->data[pos]);
}

int	stack_push(t_stack *s, int val)
{
	if (!s || !s->data || s->size + 1 >= s->cap)
		return (0);
	s->head = (s->head - 1 + s->cap) % s->cap;
	s->data[s->head] = val;
	s->size++;
	return (1);
}

int	stack_pop(t_stack *s, int *out)
{
	if (!s || !s->data || s->size <= 0)
		return (0);
	if (out)
		*out = s->data[s->head];
	s->head = (s->head + 1) % s->cap;
	s->size--;
	return (1);
}