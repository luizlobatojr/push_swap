/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   test_push.c                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/16 06:19:01 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/16 19:39:29 by lubatist         ###   ########.fr       */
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

int	main(void)
{
	t_stack	a;
	t_stack	b;

	ft_stack_init(&a);
	ft_stack_init(&b);
	ft_stack_add_back(&a, ft_node_new(10));
	ft_stack_add_back(&a, ft_node_new(20));
	ft_stack_add_back(&a, ft_node_new(30));
	printf("Inicial:\n");
	print_stack("A", &a);
	print_stack("B", &b);
	pb(&a, &b);
	printf("\nDepois de pb:\n");
	print_stack("A", &a);
	print_stack("B", &b);
	pa(&a, &b);
	printf("\nDepois de pa:\n");
	print_stack("A", &a);
	print_stack("B", &b);
	ft_stack_clear(&a);
	ft_stack_clear(&b);
	return (0);
}
