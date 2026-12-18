/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   test_duplicates.c                                  :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/17 07:47:06 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/17 13:53:48 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"
#include <stdio.h>

static void	add_number(t_stack *stack, int value)
{
	t_node	*node;

	node = ft_node_new(value);
	if (!node)
		return ;
	ft_stack_add_back(stack, node);
}

int	main(void)
{
	t_stack	stack;

	ft_stack_init(&stack);
	add_number(&stack, 10);
	add_number(&stack, 20);
	add_number(&stack, 30);
	printf("Sem duplicados: %d\n",
		ft_check_duplicates(&stack));
	ft_stack_clear(&stack);
	ft_stack_init(&stack);
	add_number(&stack, 10);
	add_number(&stack, 20);
	add_number(&stack, 10);
	printf("Com duplicados: %d\n",
		ft_check_duplicates(&stack));
	ft_stack_clear(&stack);
	return (0);
}
