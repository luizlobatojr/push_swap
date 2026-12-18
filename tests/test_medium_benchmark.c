/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   test_medium_benchmark.c                            :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/18 09:33:07 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/18 09:51:13 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   test_medium_benchmark.c                            :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/* ************************************************************************** */
/*
#include "push_swap.h"
#include <stdio.h>

static unsigned long	g_operations;

void	__real_pa(t_stack *a, t_stack *b);
void	__real_pb(t_stack *a, t_stack *b);
void	__real_ra(t_stack *a);
void	__real_rb(t_stack *b);
void	__real_rrb(t_stack *b);

void	__wrap_pa(t_stack *a, t_stack *b)
{
	g_operations++;
	__real_pa(a, b);
}

void	__wrap_pb(t_stack *a, t_stack *b)
{
	g_operations++;
	__real_pb(a, b);
}

void	__wrap_ra(t_stack *a)
{
	g_operations++;
	__real_ra(a);
}

void	__wrap_rb(t_stack *b)
{
	g_operations++;
	__real_rb(b);
}

void	__wrap_rrb(t_stack *b)
{
	g_operations++;
	__real_rrb(b);
}

static void	shuffle(int *values, int size)
{
	int	i;
	int	j;
	int	temp;

	i = size - 1;
	while (i > 0)
	{
		j = rand() % (i + 1);
		temp = values[i];
		values[i] = values[j];
		values[j] = temp;
		i--;
	}
}

static int check_result(t_stack *a, t_stack *b)
{
	t_node	*current;
	t_node	*previous;
	int		expected;

	if (b->size != 0 || !a->top)
		return (0);
	current = a->top;
	previous = NULL;
	expected = 0;
	while (current)
	{
		if (current->prev != previous)
			return (0);
		if (current->index != expected)
			return (0);
		previous = current;
		current = current->next;
		expected++;
	}
	return (expected == a->size && previous->next == NULL);
}

static int	build_stack(t_stack *a, int *values, int size)
{
	t_node	*node;
	int		i;

	i = 0;
	while (i < size)
	{
		node = ft_node_new(values[i]);
		if (!node)
			return (0);
		ft_stack_add_back(a, node);
		i++;
	}
	return (1);
}

static int	run_trial(int size, unsigned long *operations)
{
	t_stack	a;
	t_stack	b;
	int		*values;
	int		result;

	ft_stack_init(&a);
	ft_stack_init(&b);
	values = malloc(sizeof(int) * size);
	if (!values)
		return (0);
	for (int i = 0; i < size; i++)
		values[i] = i;
	shuffle(values, size);
	if (!build_stack(&a, values, size))
	{
		free(values);
		ft_stack_clear(&a);
		return (0);
	}
	free(values);
	ft_index_stack(&a);
	g_operations = 0;
	medium_sort(&a, &b);
	*operations = g_operations;
	result = check_result(&a, &b);
	ft_stack_clear(&a);
	ft_stack_clear(&b);
	return (result);
}

int	main(void)
{
	int	sizes[2] = {100, 500};
	int	i;
	int	trial;
	unsigned long	operations;
	unsigned long	max_operations;

	srand(42);
	i = 0;
	while (i < 2)
	{
		max_operations = 0;
		trial = 0;
		while (trial < 5)
		{
			if (!run_trial(sizes[i], &operations))
				return (fprintf(stderr, "FAIL\n"), 1);
			if (operations > max_operations)
				max_operations = operations;
			fprintf(stderr, "%d elements, trial %d: %lu ops\n",
					sizes[i], trial + 1, operations);
			trial++;
		}
		fprintf(stderr, "MAX %d: %lu operations\n",
				sizes[i], max_operations);
		i++;
	}
	return (0);
}
*/
