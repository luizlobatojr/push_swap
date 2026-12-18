/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   test_reverse_rotate.c                              :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/16 10:55:12 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/16 19:37:21 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"
#include <stdio.h>

static void	print_stack(char *name, t_stack *stack)
{
	t_node	*current;

	printf("%s: ", name);
	current = stack->top;
	while (current)
	{
		printf("%d ", current->value);
		current = current->next;
	}
	printf("\n");
}

static void	check_links(t_stack *stack)
{
	t_node	*current;
	t_node	*previous;

	current = stack->top;
	previous = NULL;
	while (current)
	{
		if (current->prev != previous)
			printf("ERRO: prev inconsistente!\n");
		previous = current;
		current = current->next;
	}
	if (previous && previous->next)
		printf("ERRO: next inconsistente!\n");
	else
		printf("Links OK!\n");
}

int	main(void)
{
	t_stack	a;
	t_stack	b;

	ft_stack_init(&a);
	ft_stack_init(&b);
	ft_stack_add_back(&a, ft_node_new(10));
	ft_stack_add_back(&a, ft_node_new(20));
	ft_stack_add_back(&a, ft_node_new(30));
	ft_stack_add_back(&b, ft_node_new(40));
	ft_stack_add_back(&b, ft_node_new(50));
	printf("Antes:\n");
	print_stack("A", &a);
	print_stack("B", &b);
	rrr(&a, &b);
	printf("\nDepois de rrr:\n");
	print_stack("A", &a);
	print_stack("B", &b);
	check_links(&a);
	check_links(&b);
	ft_stack_clear(&a);
	ft_stack_clear(&b);
	return (0);
}
